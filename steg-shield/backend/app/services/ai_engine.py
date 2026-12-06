"""
STEG-SHIELD AI Engine
Bộ não AI phân tích bạo lực học đường bằng PhoBERT

Hai chế độ:
  - Rule-based (mặc định, luôn sẵn): từ khóa + sentiment đơn giản.
  - PhoBERT fine-tune qua HF Serverless Inference API (khi đặt HF_MODEL_ID):
    thử 1 lần, timeout ngắn; bất kỳ lỗi nào → tự fallback rule-based, không crash.
"""
import httpx
from typing import List, Dict, Any, Optional, Tuple
import re
from collections import Counter

# torch/transformers là TUỲ CHỌN: môi trường cloud free (Render 512MB) không cài —
# engine tự chạy rule-based + HF Inference API; máy local/offline kit cài đủ → PhoBERT.
try:  # pragma: no cover - nhánh có torch đã được test đầy đủ qua pytest
    import torch
    from transformers import AutoModel, AutoTokenizer
    TORCH_AVAILABLE = True
except ImportError:
    torch = None
    AutoModel = None
    AutoTokenizer = None
    TORCH_AVAILABLE = False

from app.core.config import settings
from app.models.schema import EvidenceData, ReportAnalysisResult, ReportLevel, ViolenceType


class AIAnalysisEngine:
    """
    AI Engine phân tích bạo lực học đường
    Sử dụng PhoBERT cho sentiment analysis và classification
    """

    def __init__(self):
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu') if TORCH_AVAILABLE else None
        self.model = None
        self.tokenizer = None
        self._load_model()

        # Từ khóa và patterns cho phân loại
        self._load_keywords()

    def _load_model(self):
        """Load PhoBERT model và tokenizer"""
        if not TORCH_AVAILABLE:
            print("torch/transformers not installed — using rule-based + HF Inference API fallback")
            return
        try:
            print("Loading PhoBERT model...")
            self.tokenizer = AutoTokenizer.from_pretrained(settings.PHOBERT_TOKENIZER_PATH)
            self.model = AutoModel.from_pretrained(settings.PHOBERT_MODEL_PATH)
            self.model.to(self.device)
            self.model.eval()
            print(f"PhoBERT loaded successfully on {self.device}")
        except Exception as e:
            print(f"Error loading PhoBERT: {e}")
            print("Using rule-based fallback")

    def _load_keywords(self):
        """Load từ khóa và patterns cho phân loại"""
        # Keywords cho mỗi cấp độ
        self.level_1_keywords = [
            "mâu thuẫn", "xích mích", "cãi nhau", "hiểu lầm",
            "không vui", "bức xúc", "không đồng tình", "vcl", "bực", "chửi thề"
        ]

        self.level_2_keywords = [
            "tẩy chay", "nói xấu", "bôi nhọ", "đòn XK",
            "lạnh nhạt", "làm ngơ", "bỏ ngoài tai", "coi thường",
            "không nói chuyện", "cô lập", "lạnh lùng", "óc chó", "hãm",
            "kick", "lập nhóm riêng", "xa lánh", "bỏ rơi"
        ]

        self.level_3_keywords = [
            "đe dọa", "dọa nạt", "quay phim", "chụp hình",
            "blackmail", "tống tiền", "bêu rếu", "lộ clip", "tung clip", "clip",
            "nhục mạ", "xúc phạm", "vũ khục", "thương lượng", "bóc phốt",
            "danh dự", "nhân phẩm", "tự do", "200k", "tiền bảo kê", "momo",
            "chuyển tiền", "ảnh nóng", "dọa tung"
        ]

        self.level_4_keywords = [
            "đánh", "tát", "đá", "tấn công", "bạo lực", "tuýp sắt", "gậy sắt",
            "đau", "thương", "chảy máu", "bầm", "hẹn đánh", "bãi đất trống",
            "đe dọa tính mạng", "giết", "tử", "nguy hiểm", "chém", "tẩn", "đập",
            "vũ khí", "dao", "súng", "hung khí", "xử", "đấm vỡ mồm", "cho ăn đòn"
        ]

        # Keywords cho loại bạo lực
        self.violence_type_keywords = {
            ViolenceType.PHYSICAL: ["đánh", "tát", "đá", "tấn công", "bạo lực", "đau"],
            ViolenceType.VERBAL: ["chửi", "măng", "nói xấu", "bôi nhọ", "xúc phạm"],
            ViolenceType.SOCIAL: ["tẩy chay", "cô lập", "lạnh nhạt", "làm ngơ"],
            ViolenceType.CYBER: ["đàn em", "nhóm", "facebook", "zalo", "tiktok", "lên mạng"],
            ViolenceType.PSYCHOLOGICAL: ["mỉa mai", "châm chọc", "thao túng", "kiểm soát"]
        }

    # Nhãn model fine-tune (notebook Colab) → cấp độ. Chấp nhận cả LABEL_n
    # (nếu config id2label không được giữ) và tên nhãn có dấu/không dấu.
    HF_LABEL_TO_LEVEL = {
        "label_0": 0, "label_1": 1, "label_2": 2, "label_3": 3, "label_4": 4,
        "0": 0, "1": 1, "2": 2, "3": 3, "4": 4,
        "binh thuong": 0, "binh_thuong": 0, "normal": 0,
        "mau thuan nho": 1, "mau_thuan_nho": 1, "minor conflict": 1,
        "tay chay/noi xau": 2, "tay_chay/noi_xau": 2, "tay chay": 2, "ostracize": 2,
        "de doa danh du": 3, "de_doa_danh_du": 3, "threat": 3,
        "bao luc vat ly": 4, "bao_luc_vat_ly": 4, "physical violence": 4,
    }

    def _hf_classify(self, combined_text: str) -> Optional[Tuple[int, float]]:
        """
        Gọi HF Serverless Inference API (model fine-tune đã push private).
        Trả về (cấp độ 0-4, confidence) hoặc None nếu chưa cấu hình / lỗi /
        quá hạn — caller tự dùng kết quả rule-based.
        """
        if not settings.HF_MODEL_ID:
            return None
        url = f"https://api-inference.huggingface.co/models/{settings.HF_MODEL_ID}"
        headers = {"Content-Type": "application/json"}
        if settings.HF_TOKEN:
            headers["Authorization"] = f"Bearer {settings.HF_TOKEN}"
        try:
            resp = httpx.post(
                url,
                headers=headers,
                json={"inputs": combined_text[:1000]},
                timeout=settings.HF_TIMEOUT_SECONDS,
            )
            if resp.status_code != 200:
                print(f"[ai_engine] HF API {resp.status_code} — fallback rule-based")
                return None
            scores = resp.json()
            # pipeline text-classification: [[{label, score}, ...]]
            if scores and isinstance(scores[0], list):
                scores = scores[0]
            if not scores:
                return None
            best = max(scores, key=lambda s: s.get("score", 0))
            level = self.HF_LABEL_TO_LEVEL.get(str(best.get("label", "")).lower())
            if level is None:
                print(f"[ai_engine] Nhãn lạ từ HF: {best.get('label')}")
                return None
            return level, float(best.get("score", 0.5))
        except Exception as e:
            print(f"[ai_engine] HF API lỗi ({e}) — fallback rule-based")
            return None

    async def analyze_report(self, evidence: EvidenceData) -> ReportAnalysisResult:
        """
        Phân tích báo cáo và trả về cấp độ khẩn cấp

        Process:
        1. Trích xuất văn bản từ evidence
        2. Sentiment Analysis bằng PhoBERT
        3. Pattern Matching cho keywords
        4. Phân loại 4 cấp độ
        5. Xác định loại bạo lực

        Args:
            evidence: Dữ liệu bằng chứng

        Returns:
            ReportAnalysisResult với kết quả phân tích
        """
        # 1. Trích xuất văn bản
        all_texts = self._extract_texts(evidence)

        if not all_texts:
            return self._default_result()

        # 2. Sentiment Analysis
        sentiment_score = self._analyze_sentiment(all_texts)

        # 3. Pattern Matching
        level_scores = self._calculate_level_scores(all_texts)
        violence_type = self._detect_violence_type(all_texts)

        # 4. Xác định cấp độ
        level = self._classify_level(level_scores, sentiment_score)

        # 5. Extract key phrases
        key_phrases = self._extract_key_phrases(all_texts)

        # 6. Generate recommendation
        recommendation = self._generate_recommendation(level, violence_type)

        # 7. Calculate confidence
        confidence = self._calculate_confidence(level_scores, sentiment_score)

        # 7b. PhoBERT fine-tune (nếu đặt HF_MODEL_ID) — chỉ bao giờ NÂNG cấp
        # so với rule-based, không hạ cấp (thiên về an toàn cho học sinh).
        hf_result = self._hf_classify(" ".join(all_texts))
        if hf_result is not None:
            hf_level, hf_conf = hf_result
            if hf_level > int(level.value):
                level = ReportLevel(str(hf_level))
                confidence = max(confidence, hf_conf)
                recommendation = self._generate_recommendation(level, violence_type)

        # 8. Identify risk factors
        risk_factors = self._identify_risk_factors(all_texts, level)

        return ReportAnalysisResult(
            level=level,
            confidence=confidence,
            violence_type=violence_type,
            risk_factors=risk_factors,
            sentiment_score=sentiment_score,
            recommendation=recommendation,
            key_phrases=key_phrases
        )

    def _extract_texts(self, evidence: EvidenceData) -> List[str]:
        """Trích xuất tất cả văn bản từ evidence"""
        texts = []

        # Từ messages
        texts.extend(evidence.messages)

        # Từ description
        if evidence.description:
            texts.append(evidence.description)

        # Từ additional_context
        if evidence.additional_context:
            texts.append(evidence.additional_context)

        return [t.lower() for t in texts if t]

    def _analyze_sentiment(self, texts: List[str]) -> float:
        """
        Phân tích sentiment với PhoBERT
        Returns: Score từ -1 (negative) đến 1 (positive)
        """
        if not texts or not self.model:
            # Fallback: rule-based
            return self._rule_based_sentiment(texts)

        try:
            # Combine texts
            combined_text = " ".join(texts)

            # Tokenize
            tokens = self.tokenizer(combined_text, return_tensors='pt', truncation=True, max_length=256)
            tokens = {k: v.to(self.device) for k, v in tokens.items()}

            # Get embeddings
            with torch.no_grad():
                outputs = self.model(**tokens)
                embeddings = outputs.last_hidden_state[:, 0, :].cpu().numpy()

            # Simple sentiment classification (should be fine-tuned for better results)
            # For now, use rule-based as fallback
            return self._rule_based_sentiment(texts)

        except Exception as e:
            print(f"Sentiment analysis error: {e}")
            return self._rule_based_sentiment(texts)

    def _rule_based_sentiment(self, texts: List[str]) -> float:
        """Rule-based sentiment analysis fallback"""
        negative_words = ["đau", "buồn", "sợ", "khủng", "đáng", "ghét", "ghê", "kinh"]
        positive_words = ["vui", "hạnh phúc", "thích", "yêu", "tốt", "đẹp"]

        combined = " ".join(texts)

        neg_count = sum(1 for word in negative_words if word in combined)
        pos_count = sum(1 for word in positive_words if word in combined)

        if neg_count + pos_count == 0:
            return 0

        score = (pos_count - neg_count) / (neg_count + pos_count)
        return max(-1, min(1, score))

    def _calculate_level_scores(self, texts: List[str]) -> Dict[int, float]:
        """Tính score cho mỗi cấp độ dựa trên keyword matching"""
        combined = " ".join(texts)

        scores = {
            1: sum(1 for kw in self.level_1_keywords if kw in combined),
            2: sum(1 for kw in self.level_2_keywords if kw in combined),
            3: sum(1 for kw in self.level_3_keywords if kw in combined),
            4: sum(1 for kw in self.level_4_keywords if kw in combined)
        }

        return scores

    def _detect_violence_type(self, texts: List[str]) -> ViolenceType:
        """Phát hiện loại bạo lực"""
        combined = " ".join(texts)

        scores = {}
        for vtype, keywords in self.violence_type_keywords.items():
            scores[vtype] = sum(1 for kw in keywords if kw in combined)

        return max(scores.keys(), key=lambda k: scores[k])

    def _classify_level(self, level_scores: Dict[int, float], sentiment_score: float) -> ReportLevel:
        """Phân loại cấp độ dựa trên scores và sentiment"""
        # Level 4 has highest priority
        if level_scores[4] > 0:
            return ReportLevel.LEVEL_4
        elif level_scores[3] > 0:
            return ReportLevel.LEVEL_3
        elif level_scores[2] >= 2:  # Need at least 2 keywords for level 2
            return ReportLevel.LEVEL_2
        elif level_scores[1] > 0 or sentiment_score < -0.3:
            return ReportLevel.LEVEL_1
        else:
            return ReportLevel.LEVEL_1  # Default to lowest level

    def _extract_key_phrases(self, texts: List[str]) -> List[str]:
        """Trích xuất các phrases quan trọng"""
        key_phrases = []

        combined = " ".join(texts)

        # Extract common phrases
        for level_keywords in [self.level_3_keywords, self.level_4_keywords]:
            for kw in level_keywords:
                if kw in combined and kw not in key_phrases:
                    key_phrases.append(kw)

        return key_phrases[:5]  # Return top 5

    def _generate_recommendation(self, level: ReportLevel, vtype: ViolenceType) -> str:
        """Generate recommendation based on level and type"""
        recommendations = {
            ReportLevel.LEVEL_1: "Mâu thuẫn nhỏ cần sự hòa giải của GVCN. Tổ chức tiết sinh hoạt lớp để giải quyết.",
            ReportLevel.LEVEL_2: "Có dấu hiệu tẩy chay/nói xấu. Cần can thiệp của Tổ tư vấn tâm lý. Gặp riêng các bên liên quan.",
            ReportLevel.LEVEL_3: "Đe dọa danh dự/sức khỏe. Cần thông báo khẩn cho BGH và GVCN. Theo dõi chặt chẽ.",
            ReportLevel.LEVEL_4: "BẮT ĐẦU ĐỘ: Bạo lực vật lý! Kích hoạt báo động đỏ cho BGH và cơ quan chức năng theo Nghị định 80/2017/NĐ-CP."
        }

        base = recommendations.get(level, "")
        type_suffix = {
            ViolenceType.PHYSICAL: " Ưu tiên an toàn thể chất.",
            ViolenceType.VERBAL: " Cần giáo dục về ngôn từ.",
            ViolenceType.SOCIAL: " Tái tích hợp nhóm bạn.",
            ViolenceType.CYBER: " Kiểm soát mạng xã hội.",
            ViolenceType.PSYCHOLOGICAL: " Hỗ trợ tâm lý chuyên sâu."
        }

        return base + type_suffix.get(vtype, "")

    def _calculate_confidence(self, level_scores: Dict[int, float], sentiment_score: float) -> float:
        """Tính confidence score"""
        total_keywords = sum(level_scores.values())
        if total_keywords == 0:
            return 0.5  # Default medium confidence

        # More keywords + strong sentiment = higher confidence
        confidence = min(0.95, 0.5 + (total_keywords * 0.1) + abs(sentiment_score) * 0.2)
        return round(confidence, 2)

    def _identify_risk_factors(self, texts: List[str], level: ReportLevel) -> List[str]:
        """Identify risk factors"""
        risk_factors = []

        combined = " ".join(texts)

        if "quay phim" in combined or "chụp hình" in combined:
            risk_factors.append("Có bằng chứng hình ảnh")
        if "nhóm" in combined or "đàn em" in combined:
            risk_factors.append("Có dấu hiệu băng nhóm")
        if "nhiều lần" in combined or "lâu" in combined:
            risk_factors.append("Xảy ra trong thời gian dài")
        if "facebook" in combined or "zalo" in combined:
            risk_factors.append("Trên không gian mạng")
        if level == ReportLevel.LEVEL_4:
            risk_factors.append("Nguy cơ tổn thương thể chất")

        return risk_factors

    def _default_result(self) -> ReportAnalysisResult:
        """Default result when no text available"""
        return ReportAnalysisResult(
            level=ReportLevel.LEVEL_1,
            confidence=0.3,
            violence_type=ViolenceType.VERBAL,
            risk_factors=[],
            sentiment_score=0,
            recommendation="Không đủ dữ liệu để phân tích. Cần thu thập thêm bằng chứng.",
            key_phrases=[]
        )


# Singleton instance
ai_engine = AIAnalysisEngine()
