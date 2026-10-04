/**
 * STEG-SHIELD - Main Page
 * Website trường THPT Dương Văn Thì (Fake để tích hợp Easter Egg)
 * Clone giao diện website trường học phổ thông
 */

'use client'

import { useState, useEffect } from 'react'
import { useRouter } from 'next/navigation'
import HiddenPortal from '@/components/HiddenPortal'
import PanicButton from '@/components/PanicButton'
import { Home, Users, Calendar, BookOpen, Phone, Mail, Facebook, Youtube } from 'lucide-react'

export default function HomePage() {
  const router = useRouter()
  const [showPanicMode, setShowPanicMode] = useState(false)
  const [currentTime, setCurrentTime] = useState(new Date())
  const [currentSlide, setCurrentSlide] = useState(0)

  // Update time
  useEffect(() => {
    const timer = setInterval(() => setCurrentTime(new Date()), 1000)
    return () => clearInterval(timer)
  }, [])

  // Auto slide
  useEffect(() => {
    const slideTimer = setInterval(() => {
      setCurrentSlide((prev) => (prev + 1) % 3)
    }, 5000)
    return () => clearInterval(slideTimer)
  }, [])

  const handleActivatePortal = () => {
    router.push('/secure-portal')
  }

  const handlePanicMode = () => {
    setShowPanicMode(true)
    setTimeout(() => setShowPanicMode(false), 5000)
  }

  if (showPanicMode) {
    return <PanicView onExit={() => setShowPanicMode(false)} />
  }

  const slides = [
    {
      title: "TRƯỜNG THPT DƯƠNG VĂN THÌ",
      subtitle: "Uy tín - Tử tế - Bản lĩnh",
      bg: "from-blue-600 to-blue-800"
    },
    {
      title: "NĂM HỌC MỚI 2026 - 2027",
      subtitle: "Bắt đầu hành trình vươn cao",
      bg: "from-green-600 to-green-800"
    },
    {
      title: "CHƯƠNG TRÌNH TỰ ĐỘNG XÃ HỘI",
      subtitle: "Học sinh tử tế - Lan tỏa yêu thương",
      bg: "from-orange-500 to-orange-700"
    }
  ]

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Easter Egg Portal - Hidden Entry */}
      <HiddenPortal onActivate={handleActivatePortal} />

      {/* Panic Button - Hidden Shortcut */}
      <PanicButton onActivate={handlePanicMode} />

      {/* Top Bar */}
      <div className="bg-blue-950 text-white py-2">
        <div className="container mx-auto px-4 flex justify-between items-center text-sm">
          <div className="flex items-center gap-4">
            <span>📍 123 Đường số 8, KP.3, P.Long Thạnh, TP. Thủ Đức, TP.HCM</span>
          </div>
          <div className="flex items-center gap-4">
            <span>📞 (028) 3899 1234</span>
            <span>✉️ thptduongvanthi@tphcm.edu.vn</span>
          </div>
        </div>
      </div>

      {/* Header */}
      <header className="bg-white shadow-md sticky top-0 z-40">
        <div className="container mx-auto px-4">
          <div className="flex items-center justify-between py-4">
            {/* Logo */}
            <div className="flex items-center gap-4">
              <div className="w-16 h-16 bg-gradient-to-br from-blue-600 to-blue-800 rounded-full flex items-center justify-center shadow-lg">
                <div className="text-center">
                  <div className="text-white text-2xl font-bold">D</div>
                  <div className="text-white text-xs font-bold">VT</div>
                </div>
              </div>
              <div>
                <h1 className="text-xl font-bold text-blue-950">
                  TRƯỜNG THPT DƯƠNG VĂN THÌ
                </h1>
                <p className="text-sm text-gray-600">
                  Cơ sở giáo dục uy tín tại TP. Thủ Đức
                </p>
              </div>
            </div>

            {/* Navigation */}
            <nav className="hidden lg:flex items-center gap-8">
              <a href="#" className="flex items-center gap-2 text-blue-600 font-semibold border-b-2 border-blue-600 pb-1">
                <Home size={18} />
                Trang chủ
              </a>
              <a href="#" className="flex items-center gap-2 text-gray-700 hover:text-blue-600 transition">
                <BookOpen size={18} />
                Giáo dục
              </a>
              <a href="#" className="flex items-center gap-2 text-gray-700 hover:text-blue-600 transition">
                <Users size={18} />
                Tổ chức
              </a>
              <a href="#" className="flex items-center gap-2 text-gray-700 hover:text-blue-600 transition">
                <Calendar size={18} />
                Tin tức
              </a>
              <a href="#" className="flex items-center gap-2 text-gray-700 hover:text-blue-600 transition">
                <Phone size={18} />
                Liên hệ
              </a>
            </nav>

            {/* Login Button */}
            <button className="bg-blue-600 text-white px-6 py-2 rounded-lg hover:bg-blue-700 transition font-semibold">
              Học trực tuyến
            </button>
          </div>
        </div>
      </header>

      {/* Hero Slider */}
      <div className="relative h-96 overflow-hidden">
        {slides.map((slide, index) => (
          <div
            key={index}
            className={`absolute inset-0 transition-opacity duration-1000 bg-gradient-to-br ${slide.bg} ${
              index === currentSlide ? 'opacity-100' : 'opacity-0'
            }`}
          >
            <div className="container mx-auto px-4 h-full flex items-center justify-center text-white text-center">
              <div>
                <h2 className="text-5xl font-bold mb-4">{slide.title}</h2>
                <p className="text-2xl">{slide.subtitle}</p>
              </div>
            </div>
          </div>
        ))}

        {/* Slide Indicators */}
        <div className="absolute bottom-8 left-1/2 transform -translate-x-1/2 flex gap-2">
          {slides.map((_, index) => (
            <button
              key={index}
              onClick={() => setCurrentSlide(index)}
              className={`w-3 h-3 rounded-full transition ${
                index === currentSlide ? 'bg-white' : 'bg-white/50'
              }`}
            />
          ))}
        </div>
      </div>

      {/* Main Content */}
      <div className="container mx-auto px-4 py-12">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Main Content */}
          <div className="lg:col-span-2 space-y-8">
            {/* Notice Board */}
            <div className="bg-white rounded-xl shadow-md overflow-hidden">
              <div className="bg-blue-600 text-white px-6 py-4">
                <h2 className="text-xl font-bold flex items-center gap-2">
                  📢 THÔNG BÁO MỚI NHẤT
                </h2>
              </div>
              <div className="p-6">
                <div className="space-y-4">
                  <NoticeItem
                    date="15/08/2026"
                    title="Thông báo về việc thu học phí học kỳ I năm học 2026-2027"
                    tag="Học phí"
                    hot
                  />
                  <NoticeItem
                    date="10/08/2026"
                    title="Lịch thi giữa kỳ I - Khối 10, 11, 12"
                    tag="Thi"
                  />
                  <NoticeItem
                    date="05/08/2026"
                    title="Khai giảng năm học mới 2026-2027"
                    tag="Sự kiện"
                  />
                  <NoticeItem
                    date="01/08/2026"
                    title="Thời khóa biểu năm học 2026-2027"
                    tag="TKB"
                  />
                </div>
              </div>
            </div>

            {/* News Section */}
            <div className="bg-white rounded-xl shadow-md overflow-hidden">
              <div className="bg-green-600 text-white px-6 py-4">
                <h2 className="text-xl font-bold flex items-center gap-2">
                  📰 TIN TỨC HOẠT ĐỘNG
                </h2>
              </div>
              <div className="p-6">
                <div className="space-y-6">
                  <NewsItem
                    image="🏆"
                    title="Học sinh trường THPT Dương Văn Thì đạt giải Nhất quốc gia cuộc thi Sáng tạo trẻ"
                    excerpt="Em Nguyễn Bảo Phúc (11A4) đã xuất sắc giành giải Nhất cuộc thi Sáng kiến phòng chống bạo lực học đường cấp quốc gia..."
                    date="16/06/2026"
                  />
                  <NewsItem
                    image="🎖️"
                    title="Lễ tưởng niệm các Anh hùng liệt sĩ và phát động đền ơn đáp nghĩa"
                    excerpt="Sáng ngày 15/8, trường THPT Dương Văn Thì đã long trọng tổ chức lễ tưởng niệm các Anh hùng liệt sĩ..."
                    date="15/08/2026"
                  />
                  <NewsItem
                    image="📚"
                    title="Khởi động chương trình 'Học sinh tử tế' năm học 2026-2027"
                    excerpt="Với mong muốn giáo dục đạo đức lối sống cho học sinh, trường tiếp tục triển khai chương trình..."
                    date="10/08/2026"
                  />
                </div>
              </div>
            </div>
          </div>

          {/* Sidebar */}
          <div className="space-y-8">
            {/* Anti-Bullying Campaign - WITH EASTER EGG */}
            <div className="bg-gradient-to-br from-orange-50 to-red-50 rounded-xl shadow-md overflow-hidden border border-orange-200">
              <div className="bg-orange-600 text-white px-6 py-4">
                <h2 className="text-lg font-bold flex items-center gap-2">
                  🛡️ PHÒNG CHỐNG BẠO LỰC HỌC ĐƯỜNG
                </h2>
              </div>
              <div className="p-6">
                <p className="text-gray-700 text-sm mb-4">
                  Học sinh thân mến! Hãy là những người bạn tử tế và lên tiếng khi thấy
                  bạn bè gặp khó khăn.
                </p>

                {/* Easter Egg Visual Cue - Subtle */}
                <div className="bg-white rounded-lg p-4 mb-4">
                  <p className="text-sm font-semibold text-gray-800 mb-2">
                    NÊN NẺNG CỦA TRƯỜNG
                  </p>
                  <ul className="text-sm text-gray-600 space-y-1">
                    <li>✓ Tôn trọng bạn bè</li>
                    <li>✓ Không tẩy chay, nói xấu</li>
                    <li>✓ Đến trường học vui vẻ</li>
                  </ul>
                </div>

                {/* SUBTLE Easter Egg Icon */}
                <div className="flex justify-center">
                  <div className="w-16 h-16 rounded-full bg-orange-100 flex items-center justify-center opacity-30">
                    <svg className="w-10 h-10 text-orange-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" />
                    </svg>
                  </div>
                </div>

                <p className="text-xs text-orange-600 text-center mt-3 italic">
                  "Bảo vệ bạn bè - Bắt đầu từ bạn"
                </p>
              </div>
            </div>

            {/* Principal Message */}
            <div className="bg-white rounded-xl shadow-md overflow-hidden">
              <div className="bg-blue-600 text-white px-6 py-4">
                <h2 className="text-lg font-bold">LỜI HIỆU TRƯỞNG</h2>
              </div>
              <div className="p-6">
                <div className="w-24 h-24 bg-gray-200 rounded-full mx-auto mb-4 flex items-center justify-center">
                  <span className="text-4xl">👨‍🏫</span>
                </div>
                <p className="text-gray-700 text-sm text-center italic">
                  "Năm học 2026-2027, trường THPT Dương Văn Thì cam kết tạo môi trường
                  giáo dục an toàn, lành mạnh, nơi mỗi học sinh đều được phát triển toàn diện."
                </p>
              </div>
            </div>

            {/* Quick Links */}
            <div className="bg-white rounded-xl shadow-md overflow-hidden">
              <div className="bg-purple-600 text-white px-6 py-4">
                <h2 className="text-lg font-bold">LIÊN KẾT NHANH</h2>
              </div>
              <div className="p-4">
                <div className="space-y-2">
                  <QuickLink icon="📅" text="Thời khóa biểu" />
                  <QuickLink icon="📝" text="Lịch thi" />
                  <QuickLink icon="📖" text="Thư viện" />
                  <QuickLink icon="🎓" text="Tuyển sinh" />
                  <QuickLink icon="🏆" text="Thành tích" />
                  <QuickLink icon="📞" text="Liên hệ" />
                </div>
              </div>
            </div>

            {/* Social Media */}
            <div className="bg-white rounded-xl shadow-md p-6">
              <h3 className="font-bold mb-4">KẾT NỐI VỚI CHÚNG TÔI</h3>
              <div className="flex gap-4">
                <a href="#" className="w-12 h-12 bg-blue-600 text-white rounded-full flex items-center justify-center hover:bg-blue-700 transition">
                  <Facebook size={24} />
                </a>
                <a href="#" className="w-12 h-12 bg-red-600 text-white rounded-full flex items-center justify-center hover:bg-red-700 transition">
                  <Youtube size={24} />
                </a>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Stats Bar */}
      <div className="bg-blue-950 text-white py-8">
        <div className="container mx-auto px-4">
          <div className="grid grid-cols-2 md:grid-cols-4 gap-8 text-center">
            <div>
              <div className="text-4xl font-bold text-blue-400">45+</div>
              <div className="text-sm">Năm thành lập</div>
            </div>
            <div>
              <div className="text-4xl font-bold text-blue-400">2500+</div>
              <div className="text-sm">Học sinh</div>
            </div>
            <div>
              <div className="text-4xl font-bold text-blue-400">120+</div>
              <div className="text-sm">Giáo viên</div>
            </div>
            <div>
              <div className="text-4xl font-bold text-blue-400">100%</div>
              <div className="text-sm">Tuyển Đại học</div>
            </div>
          </div>
        </div>
      </div>

      {/* Footer */}
      <footer className="bg-gray-900 text-white py-12">
        <div className="container mx-auto px-4">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            <div>
              <h3 className="text-xl font-bold mb-4">TRƯỜNG THPT DƯƠNG VĂN THÌ</h3>
              <p className="text-gray-400 text-sm">
                Cơ sở giáo dục uy tín tại TP. Thủ Đức, TP.HCM. Đào tạo học sinh
                toàn diện về đức, trí, thể, mỹ.
              </p>
            </div>
            <div>
              <h3 className="text-lg font-bold mb-4">LIÊN HỆ</h3>
              <div className="space-y-2 text-sm text-gray-400">
                <p>📍 123 Đường số 8, KP.3, P.Long Thạnh, TP. Thủ Đức</p>
                <p>📞 (028) 3899 1234</p>
                <p>✉️ thptduongvanthi@tphcm.edu.vn</p>
              </div>
            </div>
            <div>
              <h3 className="text-lg font-bold mb-4">GIỜ LÀM VIỆC</h3>
              <div className="space-y-2 text-sm text-gray-400">
                <p>Thứ 2 - Thứ 6: 7:00 - 17:00</p>
                <p>Thứ 7: 7:00 - 12:00</p>
                <p>Chủ nhật: Nghỉ</p>
              </div>
            </div>
          </div>
          <div className="border-t border-gray-800 mt-8 pt-8 text-center text-sm text-gray-500">
            <p>© 2026 THPT Dương Văn Thì. All rights reserved.</p>
          </div>
        </div>
      </footer>
    </div>
  )
}

// Components
function NoticeItem({ date, title, tag, hot }: { date: string; title: string; tag: string; hot?: boolean }) {
  return (
    <div className="flex gap-4 p-4 bg-gray-50 rounded-lg hover:bg-gray-100 transition cursor-pointer">
      <div className="flex-shrink-0 w-20 text-center">
        <div className="text-blue-600 font-bold">{date.split('/')[0]}</div>
        <div className="text-xs text-gray-500">{date.split('/')[1]}/{date.split('/')[2]}</div>
      </div>
      <div className="flex-1">
        <div className="flex items-center gap-2">
          <span className={`text-xs px-2 py-1 rounded ${
            hot ? 'bg-red-100 text-red-600' : 'bg-blue-100 text-blue-600'
          }`}>
            {tag}
          </span>
          {hot && <span className="text-red-500 text-xs">🔥 HOT</span>}
        </div>
        <h3 className="font-semibold text-gray-800 mt-1 hover:text-blue-600 transition">{title}</h3>
      </div>
    </div>
  )
}

function NewsItem({ image, title, excerpt, date }: { image: string; title: string; excerpt: string; date: string }) {
  return (
    <div className="flex gap-4 p-4 bg-gray-50 rounded-lg hover:bg-gray-100 transition cursor-pointer">
      <div className="flex-shrink-0 w-20 h-20 bg-gray-200 rounded-lg flex items-center justify-center text-4xl">
        {image}
      </div>
      <div className="flex-1">
        <h3 className="font-semibold text-gray-800 mb-2 hover:text-blue-600 transition">{title}</h3>
        <p className="text-sm text-gray-600 mb-2">{excerpt}</p>
        <p className="text-xs text-gray-500">{date}</p>
      </div>
    </div>
  )
}

function QuickLink({ icon, text }: { icon: string; text: string }) {
  return (
    <a href="#" className="flex items-center gap-3 p-3 rounded-lg hover:bg-purple-50 transition group">
      <span className="text-xl">{icon}</span>
      <span className="text-gray-700 group-hover:text-purple-600">{text}</span>
    </a>
  )
}

// Panic View
function PanicView({ onExit }: { onExit: () => void }) {
  const [activeTab, setActiveTab] = useState('study')

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-md">
        <div className="container mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              <div className="w-12 h-12 bg-blue-600 rounded-full flex items-center justify-center">
                <span className="text-white text-lg font-bold">D</span>
              </div>
              <div>
                <h1 className="text-lg font-bold text-gray-800">THPT Dương Văn Thì</h1>
                <p className="text-sm text-gray-600">Học trực tuyến</p>
              </div>
            </div>
            <button onClick={onExit} className="text-gray-600 hover:text-gray-800">
              ✕
            </button>
          </div>
        </div>
      </header>

      {/* Content */}
      <div className="container mx-auto px-4 py-8">
        <div className="max-w-4xl mx-auto">
          {/* Tabs */}
          <div className="flex gap-2 mb-6">
            <button
              onClick={() => setActiveTab('study')}
              className={`px-6 py-3 rounded-lg font-semibold transition ${
                activeTab === 'study' ? 'bg-blue-600 text-white' : 'bg-white text-gray-600'
              }`}
            >
              📚 Học tập
            </button>
            <button
              onClick={() => setActiveTab('assignments')}
              className={`px-6 py-3 rounded-lg font-semibold transition ${
                activeTab === 'assignments' ? 'bg-blue-600 text-white' : 'bg-white text-gray-600'
              }`}
            >
              📝 Bài tập
            </button>
            <button
              onClick={() => setActiveTab('schedule')}
              className={`px-6 py-3 rounded-lg font-semibold transition ${
                activeTab === 'schedule' ? 'bg-blue-600 text-white' : 'bg-white text-gray-600'
              }`}
            >
              📅 Thời khóa biểu
            </button>
          </div>

          {/* Tab Content */}
          <div className="bg-white rounded-lg shadow-md p-8">
            {activeTab === 'study' && (
              <div className="space-y-4">
                <h2 className="text-xl font-bold mb-4">Nội dung học tập hôm nay</h2>
                <div className="p-4 bg-blue-50 rounded-lg">
                  <h3 className="font-semibold">Toán - Đại số 11</h3>
                  <p className="text-sm text-gray-600 mt-2">Bài tập về nhà: Chương 4, bài 1-5</p>
                </div>
                <div className="p-4 bg-green-50 rounded-lg">
                  <h3 className="font-semibold">Văn - Ngữ văn 11</h3>
                  <p className="text-sm text-gray-600 mt-2">Đọc thêm tác phẩm: Chí Phèo</p>
                </div>
              </div>
            )}
            {activeTab === 'assignments' && (
              <div className="space-y-4">
                <h2 className="text-xl font-bold mb-4">Bài tập cần nộp</h2>
                <p className="text-gray-600">Chưa có bài tập mới</p>
              </div>
            )}
            {activeTab === 'schedule' && (
              <div className="space-y-4">
                <h2 className="text-xl font-bold mb-4">Thời khóa biểu</h2>
                <p className="text-gray-600">Đang tải...</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
