import random

class HelpHandler:
    """Handler untuk semua fungsi bantuan dan menu"""
    
    def __init__(self, chatbot):
        self.chatbot = chatbot
    
    def start_conversation(self, user_id):
        """Mulai percakapan dengan AI"""
        greeting = random.choice(self.chatbot.ai_responses['greeting'])
        menu_intro = random.choice(self.chatbot.ai_responses['command_intro'])
        
        return f"""{greeting}

{menu_intro}

**🌤️ CUACA & METEOROLOGI**
• `/cuaca` - Prakiraan cuaca dengan AI analysis
• `/menu` - Lihat semua fitur tersedia

**🌍 GEMPA & GEOFISIKA**
• `/gempa` - Data gempa terkini + AI insights
• `/edukasi` - Materi edukasi interaktif

**❓ BANTUAN**
• `/help` - Panduan lengkap penggunaan

**💡 Tips:** Saya akan memberikan jawaban yang berbeda setiap kali untuk menghindari kebosanan! 😊"""
    
    def show_help_ai(self, user_id):
        """Show help dengan AI yang dinamis"""
        return """❓ **BANTUAN PENGGUNAAN AI CHATBOT**

**🤖 Cara Menggunakan AI Assistant:**

**1. 🚀 Memulai Percakapan**
   - Ketik `/start` untuk memulai
   - Atau langsung sapa saya dengan "halo"
   - AI akan menyapa dengan cara yang berbeda setiap kali

**2. 📋 Sistem Perintah**
   - Semua fitur dimulai dengan `/`
   - Contoh: `/cuaca`, `/gempa`, `/edukasi`
   - AI akan memberikan variasi jawaban

**3. 🎯 Fitur AI yang Unik**
   - **Dynamic Responses** - Jawaban berbeda setiap kali
   - **Context Awareness** - Mengingat preferensi Anda
   - **Personalized Content** - Konten disesuaikan
   - **Smart Suggestions** - Rekomendasi berdasarkan riwayat

**4. 🌟 Perintah yang Tersedia**
   - `/start` - Mulai percakapan
   - `/cuaca` - Prakiraan cuaca + AI analysis
   - `/gempa` - Data gempa + risk assessment
   - `/edukasi` - Materi pembelajaran interaktif
   - `/menu` - Lihat semua fitur
   - `/help` - Bantuan ini

**5. 💡 Tips Penggunaan**
   - AI akan memberikan insights tambahan
   - Setiap sesi akan berbeda dan menarik
   - Gunakan bahasa natural untuk percakapan
   - AI akan belajar dari preferensi Anda

**6. 🔄 Variasi Konten**
   - Jawaban tidak monoton
   - Analisis yang berbeda setiap kali
   - Rekomendasi yang personal
   - Insights yang relevan

**Contoh Interaksi:**
```
/start
/cuaca
/gempa
/edukasi
```

**AI siap memberikan pengalaman yang unik dan menarik!** ✨"""
    
    def show_menu_ai(self, user_id):
        """Show menu dengan AI yang dinamis"""
        return """📋 **MENU FITUR AI CHATBOT**

**🌤️ CUACA & METEOROLOGI**
• `/cuaca` - Prakiraan cuaca dengan AI analysis
  - Deteksi lokasi otomatis
  - Pilihan wilayah manual
  - Input koordinat custom
  - Kota populer Indonesia

**🌍 GEMPA & GEOFISIKA**
• `/gempa` - Data gempa terkini + AI insights
  - Real-time data BMKG
  - Risk assessment AI
  - Historical pattern analysis
  - Tsunami warning system

**📚 EDUKASI & PEMBELAJARAN**
• `/edukasi` - Materi edukasi interaktif
  - 15 topik meteorologi & geofisika
  - Adaptive learning content
  - Interactive quiz system
  - Progress tracking

**❓ BANTUAN & PANDUAN**
• `/help` - Panduan lengkap penggunaan
• `/menu` - Lihat menu ini lagi

**🤖 AI FEATURES:**
• **Dynamic Responses** - Tidak ada jawaban yang sama
• **Context Awareness** - Mengingat preferensi user
• **Smart Analysis** - Analisis mendalam data
• **Personalized Content** - Konten disesuaikan
• **Learning Algorithm** - AI yang terus belajar

**💡 TIP:** Setiap kali Anda menggunakan fitur, AI akan memberikan pengalaman yang berbeda dan menarik! 🚀"""
    
    def show_invalid_command_ai(self, command, user_id):
        """Show invalid command dengan AI yang dinamis"""
        responses = [
            f"❌ Oops! Perintah `{command}` tidak dikenali. Mari saya bantu dengan perintah yang benar!",
            f"🤔 Hmm, `{command}` bukan perintah yang valid. Coba perintah yang tersedia ya!",
            f"😅 Perintah `{command}` tidak ada nih. Pilih dari menu yang tersedia dong!",
            f"💭 `{command}`? Sepertinya belum ada fitur itu. Coba yang lain aja!"
        ]
        
        return f"""{random.choice(responses)}

**✅ Perintah yang Tersedia:**
• `/start` - Mulai percakapan
• `/cuaca` - Prakiraan cuaca
• `/gempa` - Data gempa terkini
• `/edukasi` - Materi edukasi
• `/menu` - Lihat menu lengkap
• `/help` - Bantuan penggunaan

**💡 Tips:** AI akan memberikan jawaban yang berbeda setiap kali untuk menghindari kebosanan! 😊""" 