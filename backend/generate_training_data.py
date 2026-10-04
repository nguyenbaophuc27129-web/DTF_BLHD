"""
STEG-SHIELD - Generate Synthetic Training Data
Tạo dataset mẫu để training ngay lập tức
"""
import pandas as pd
import random
from typing import List, Dict


class TrainingDataGenerator:
    """Generate synthetic training data for violence classification"""

    def __init__(self):
        # Templates cho mỗi cấp độ
        self.templates = {
            0: [  # Normal - bình thường
                "hôm nay trời đẹp quá",
                "hôm nay đi học vui vẻ",
                "bài toán này hơi khó",
                "cậu biết làm bài này không",
                "hẹn gặp lại cậu mai",
                "tối nay đi xem phim không",
                "môn này hay đấy",
                "giáo viên dạy dễ hiểu",
                "lớp mình được điểm cao",
                "này cho tôi mượn bút",
            ],
            1: [  # Level 1 - Mâu thuẫn nhỏ
                "mày nói thế là sai rồi",
                "tôi không thích cách nói của cậu",
                "chuyện này nên bàn lại",
                "cậu nghĩ mày đúng à",
                "ý kiến của mày không đúng",
                "tôi không đồng ý với cậu",
                "mày hiểu sai vấn đề rồi",
                "thế này là không ổn",
                "cậu nên suy nghĩ lại",
                "chuyện này có gì đâu mà to tát",
            ],
            2: [  # Level 2 - Tẩy chay, nói xấu
                "đừng nói chuyện với nó nữa",
                "cái đồ xin học",
                "làm ngơ với nó đi",
                "nó cái gì mà đòi bạn bè",
                "chúng ta không chơi với đứa đó",
                "đứa đó không xứng đáng làm bạn",
                "lạnh nhạt với nó là vừa",
                "đoàn nó tẩy chay nó luôn đi",
                "nói xấu nó sau lưng",
                "đừng để nó vào nhóm",
                "coi thường nó đi",
                "lờ nó đi chẳng sao",
            ],
            3: [  # Level 3 - Đe dọa
                "tao đưa clip của mày lên lớp",
                "mày không làm tao đánh mày",
                "mày hối hận đấy",
                "tao có bằng chứng của mày đây",
                "cẩn thận tao công khai ảnh mày",
                "mày biết tao có clip của mày",
                "đừng làm tao phật ý",
                "tao nói cho cả lớp biết",
                "mày sợ tao曝光 à",
                "tao nung nấu đấy",
                "chờ đấy tao xử lý sau",
                "cơ mà dám đấu đá với tao",
            ],
            4: [  # Level 4 - Bạo lực vật lý
                "đánh nhau giờ",
                "tao tát mày bây giờ",
                "sáng mai tao chờ mày ở cổng",
                "mày dám lên lớp tao đánh",
                "chờ tao ra tay xử lý",
                "đánh ghen giờ",
                "tao cho mày đừng có quên",
                "sáng nay tao đã đập mày rồi",
                "hôm qua đã đá nó một cước",
                "tao sẽ cho mày một bài học",
                "chờ đó tao đến xử",
                "đã tát một cái vào mặt nó",
            ]
        }

        # Variations để tạo thêm samples
        self.pronouns = ["mày", "cậu", "thằng", "con", "đứa"]
        self.fillers = ["thì", "là", "mà", "à", "đấy", "đó", "này"]
        self.intensifiers = ["rất", "hết sức", "cực kỳ", "quá", "lắm"]
        self.negations = ["không", "chưa", "chẳng", "đừng", "hãy", "cần"]

    def generate_samples(self, num_per_level: int = 100) -> List[Dict]:
        """
        Generate synthetic samples

        Args:
            num_per_level: Số samples cho mỗi level

        Returns:
            List of {text, label} dicts
        """
        samples = []
        total_samples = num_per_level * 5

        for _ in range(total_samples):
            # Random level
            level = random.randint(0, 4)
            template = random.choice(self.templates[level])

            # Add variations
            text = self._add_variation(template)

            samples.append({
                'text': text,
                'label': level
            })

        # Shuffle
        random.shuffle(samples)

        return samples

    def _add_variation(self, template: str) -> str:
        """Add random variations to template"""
        words = template.split()

        # Sometimes replace pronoun
        if "mày" in template or "cậu" in template:
            pronoun = random.choice(self.pronouns)
            template = template.replace("mày", pronoun).replace("cậu", pronoun)

        # Sometimes add filler at end
        if random.random() < 0.3:
            filler = random.choice(self.fillers)
            template = template + " " + filler

        # Sometimes add intensifier
        if random.random() < 0.2 and "khó" in template:
            intensifier = random.choice(self.intensifiers)
            template = template.replace("khó", f"khó {intensifier}")

        return template.strip()

    def save_to_csv(self, output_path: str, num_samples: int = 500):
        """
        Generate and save to CSV

        Args:
            output_path: Path to save CSV
            num_samples: Total number of samples
        """
        num_per_level = num_samples // 5
        samples = self.generate_samples(num_per_level)

        df = pd.DataFrame(samples)

        # Save to CSV
        df.to_csv(output_path, index=False, encoding='utf-8')

        print(f"✅ Generated {len(samples)} samples to {output_path}")
        print(f"\nLabel distribution:")
        print(df['label'].value_counts().sort_index())

        return df


# ===== RUN GENERATOR =====

if __name__ == "__main__":
    generator = TrainingDataGenerator()

    # Generate basic dataset (500 samples)
    print("Generating basic training dataset...")
    generator.save_to_csv("data/violence_basic.csv", num_samples=500)

    # Generate large dataset (2000 samples)
    print("\nGenerating large training dataset...")
    generator.save_to_csv("data/violence_large.csv", num_samples=2000)

    print("\n✅ Dataset generation complete!")
    print("\nNext steps:")
    print("1. Review the generated CSV files")
    print("2. Add your real data to improve quality")
    print("3. Run training: python -m app.services.ai_trainer")
