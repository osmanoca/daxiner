"""Zimanên navrûyê: Kurmancî (bingeh), Zazakî, Soranî, Türkçe, English."""
LANGS = [("ku", "Kurmancî"), ("diq", "Zazakî"), ("ckb", "Soranî"), ("tr", "Türkçe"), ("en", "English")]
RTL = {"ckb"}
lang = "ku"

T = {
    "daxistina bilez": ("hızlı indirme", "fast downloads"),
    "➕  Lînka nû": ("➕  Yeni bağlantı", "➕  New link"),
    "▶  Bidomîne": ("▶  Devam", "▶  Resume"),
    "⏸  Rawestîne": ("⏸  Duraklat", "⏸  Pause"),
    "🗑  Jê bibe": ("🗑  Sil", "🗑  Delete"),
    "📂  Peldank": ("📂  Klasör", "📂  Folder"),
    "⏯  Hemûyan bidomîne": ("⏯  Tümünü sürdür", "⏯  Resume all"),
    "⏹  Hemûyan rawestîne": ("⏹  Tümünü duraklat", "⏹  Pause all"),
    "⚙  Mîheng": ("⚙  Ayarlar", "⚙  Settings"),
    "Navê pelî": ("Dosya adı", "File name"),
    "Mezinahî": ("Boyut", "Size"),
    "Pêşveçûn": ("İlerleme", "Progress"),
    "Lez": ("Hız", "Speed"),
    "Dema mayî": ("Kalan süre", "Time left"),
    "Rewş": ("Durum", "Status"),
    "Daxistinekê hilbijêre": ("Bir indirme seçin", "Select a download"),
    "Ducar bitikîne ji bo vekirina pelê qediyayî. Bişkoka rastê ya mişkê ji bo vebijarkên din.":
        ("Biten dosyayı açmak için çift tıklayın. Diğer seçenekler için sağ tıklayın.",
         "Double-click to open a finished file. Right-click for more options."),
    "Veke": ("Aç", "Open"),
    "Di peldankê de nîşan bide": ("Klasörde göster", "Show in folder"),
    "Bidomîne": ("Devam", "Resume"),
    "Rawestîne": ("Duraklat", "Pause"),
    "Ji serî dest pê bike": ("Baştan başlat", "Restart"),
    "Lînkê kopî bike": ("Bağlantıyı kopyala", "Copy link"),
    "Jê bibe": ("Sil", "Delete"),
    "parçe": ("parça", "parts"),
    "parçe bi hev re": ("parça aynı anda", "parts at once"),
    "tê daxistin": ("indiriliyor", "downloading"),
    "lez bi tevahî": ("toplam hız", "total speed"),
    "qediyan": ("tamamlandı", "finished"),
    "bi tevahî": ("toplam", "total"),
    "Ctrl+V: lînka di clipboardê de lê zêde bike": ("Ctrl+V: panodaki bağlantıyı ekle", "Ctrl+V: add the link from the clipboard"),
    "⚠ Server parçekirinê qebûl nake: bi yek parçeyê tê daxistin û piştî rawestandinê ji serî dest pê dike.":
        ("⚠ Sunucu parçalı indirmeyi desteklemiyor: tek parça indiriliyor, duraklatılırsa baştan başlar.",
         "⚠ Server does not support segments: downloading in one part; pausing restarts from the beginning."),
    "Nehat vekirin:": ("Açılamadı:", "Could not open:"),
    "{n} pel hîn tên daxistin. Rawestîne û derkeve?\n(Paşê ji cihê lê mabûn didomin.)":
        ("{n} dosya hâlâ iniyor. Duraklatıp çıkılsın mı?\n(Sonra kaldığı yerden devam eder.)",
         "{n} files are still downloading. Pause and quit?\n(They will resume where they left off.)"),
    "Lînka nû": ("Yeni bağlantı", "New link"),
    "Lînk (URL)": ("Bağlantı (URL)", "Link (URL)"),
    "Peldank": ("Klasör", "Folder"),
    "Hejmara parçeyan": ("Parça sayısı", "Number of parts"),
    "Paşê": ("Sonra", "Later"),
    "⬇  Daxe": ("⬇  İndir", "⬇  Download"),
    "Agahî tên girtin…": ("Bilgi alınıyor…", "Getting info…"),
    "parçekirin: erê ✔": ("parçalı indirme: evet ✔", "segments: yes ✔"),
    "server parçekirinê qebûl nake (1 parçe)": ("sunucu parçalı indirmeyi desteklemiyor (1 parça)", "server does not support segments (1 part)"),
    "Lînkeke rast binivîse (bi http:// an https:// dest pê dike).":
        ("Geçerli bir bağlantı yazın (http:// veya https:// ile başlar).", "Enter a valid link (starting with http:// or https://)."),
    "Nehat tomarkirin:": ("Kaydedilemedi:", "Could not save:"),
    "{n} daxistin dê ji lîsteyê werin rakirin.": ("{n} indirme listeden kaldırılacak.", "{n} downloads will be removed from the list."),
    "Pelên qediyayî ji komputerê jî jê bibe": ("Biten dosyaları bilgisayardan da sil", "Also delete finished files from the computer"),
    "Betal": ("İptal", "Cancel"),
    "Mîheng": ("Ayarlar", "Settings"),
    "Peldanka daxistinan": ("İndirme klasörü", "Download folder"),
    "Hejmara parçeyan ji bo her pelî (1–32)": ("Her dosya için parça sayısı (1–32)", "Parts per file (1–32)"),
    "Çend pel bi hev re werin daxistin": ("Aynı anda kaç dosya insin", "Simultaneous downloads"),
    "Gava lînka pelekî kopî bikim, bixwe bipirse": ("Bir dosya bağlantısı kopyaladığımda otomatik sor", "Ask automatically when I copy a file link"),
    "Daxistinên ji Chrome: berî daxistinê bipirse (navê pelî, peldank)":
        ("Chrome'dan gelen indirmeler: indirmeden önce sor (dosya adı, klasör)", "Downloads from Chrome: ask before downloading (file name, folder)"),
    "Bi Windowsê re dest pê bike": ("Windows ile başlat", "Start with Windows"),
    "Amade kir": ("Hazırlayan", "Made by"),
    "Tomar bike": ("Kaydet", "Save"),
    "Ziman": ("Dil", "Language"),
    # rewş (ji motorê)
    "Li bendê": ("Bekliyor", "Queued"),
    "Tê daxistin": ("İndiriliyor", "Downloading"),
    "Rawestiyayî": ("Duraklatıldı", "Paused"),
    "Qediya": ("Tamamlandı", "Finished"),
    "Xeletî": ("Hata", "Error"),
    "Hin parçe neqediyan.": ("Bazı parçalar tamamlanmadı.", "Some parts did not finish."),
    "Girêdan qut bû.": ("Bağlantı koptu.", "Connection lost."),
    "Server parçe (Range) êdî qebûl nake.": ("Sunucu artık parçalı indirmeyi kabul etmiyor.", "Server no longer accepts ranges."),
    "/ç": ("/sn", "/s"),
    "🧩  Pêveka Chrome": ("🧩  Chrome eklentisi", "🧩  Chrome extension"),
    "Pêveka Chrome saz bike": ("Chrome eklentisini kur", "Install the Chrome extension"),
    # rêberê pêvekê
    'Chrome nehat dîtin: bi xwe veke.': ('Chrome bulunamadı: kendiniz açın.', 'Chrome was not found: open it yourself.'),
    'Di Chrome de li jor rastê li ⋮ bitikîne, paşê «Uzantılar» → «Uzantıları yönet» (Extensions → Manage extensions).': ("Chrome'da sağ üstteki ⋮ simgesine tıklayın, sonra «Uzantılar» → «Uzantıları yönet».", 'In Chrome, click ⋮ at the top right, then «Extensions» → «Manage extensions».'),
    'Li jor rastê «Geliştirici modu» (Developer mode) vebike.': ('Sağ üstte «Geliştirici modu»nu açın.', 'Turn on «Developer mode» at the top right.'),
    'Li jor çepê «Paketlenmemiş öğe yükle» (Load unpacked) bitikîne.': ('Sol üstte «Paketlenmemiş öğe yükle»ye tıklayın.', 'Click «Load unpacked» at the top left.'),
    'Di paceya ku vedibe de Ctrl+V bike, Enter bike û «Klasör Seç» (Select Folder) bitikîne.': ("Açılan pencerede Ctrl+V yapın, Enter'a basın ve «Klasör Seç»e tıklayın.", 'In the window that opens, press Ctrl+V, then Enter, and click «Select Folder».'),
    'Rêya peldankê hatiye kopîkirin:': ('Klasör yolu kopyalandı:', 'The folder path has been copied:'),
    'Rêyê dîsa kopî bike': ('Yolu yeniden kopyala', 'Copy the path again'),
    'Hate kopîkirin': ('Kopyalandı', 'Copied'),
    'Qediya, bigire': ('Bitti, kapat', 'Done, close'),
    # vîdeo
    'Vîdeo daxe': ('Video indir', 'Download videos'),
    'Lîste tê girtin…': ('Liste alınıyor…', 'Getting the list…'),
    'Lîste nehat girtin': ('Liste alınamadı', 'Could not get the list'),
    'Navê vîdeoyê': ('Video adı', 'Video name'),
    'Dirêjî': ('Süre', 'Length'),
    'Hemû': ('Tümü', 'All'),
    'Tu yek': ('Hiçbiri', 'None'),
    'Kalîte': ('Kalite', 'Quality'),
    'Herî baş': ('En iyi', 'Best'),
    'Tenê deng (MP3)': ('Yalnızca ses (MP3)', 'Audio only (MP3)'),
    'Deng an vîdeo?': ('Ses mi video mu?', 'Audio or video?'),
    'Tu dixwazî çi daxî?': ('Ne indirmek istiyorsunuz?', 'What do you want to download?'),
    '🎵  Deng (MP3)': ('🎵  Ses (MP3)', '🎵  Audio (MP3)'),
    '🎬  Vîdeo': ('🎬  Video', '🎬  Video'),
    'Cara ewil amûr tên daxistin:': ('İlk kullanımda araçlar indiriliyor:', 'Downloading tools (first time only):'),
    '{n} ji {m} vîdeoyan hilbijartî': ('{m} videodan {n} tanesi seçili', '{n} of {m} videos selected'),
    'Tu vîdeo nehat dîtin.': ('Hiç video bulunamadı.', 'No videos found.'),
    'Nehat daxistin.': ('İndirilemedi.', 'Download failed.'),
    'yt-dlp nehat dîtin.': ('yt-dlp bulunamadı.', 'yt-dlp was not found.'),
    'Pelê amûrê xera ye (SHA-256 ne rast e).': ('Araç dosyası bozuk (SHA-256 uyuşmuyor).', 'The tool file is corrupt (SHA-256 mismatch).'),
    'Malper dixwaze piştrast bike ku tu ne robot î. Hinekî bisekine û dîsa biceribîne.': ('Site robot olmadığınızı doğrulamak istiyor. Biraz bekleyip yeniden deneyin.', 'The site wants to confirm you are not a robot. Wait a while and try again.'),
    'Ev vîdeo an kanal veşartî ye.': ('Bu video veya kanal gizli.', 'This video or channel is private.'),
    'TikTok lîsteya vê kanalê nade. Piştî demekê dîsa biceribîne.': ('TikTok bu kanalın listesini vermiyor. Daha sonra yeniden deneyin.', "TikTok is not giving this channel's list. Try again later."),
    'Di vê kanalê de vîdeo tune ne.': ('Bu kanalda video yok.', 'This channel has no videos.'),
    'Ev vîdeo êdî tune ye an li vir nayê dayîn.': ('Bu video artık yok veya bölgenizde sunulmuyor.', 'This video no longer exists or is not available here.'),
    'Ji bo vê vîdeoyê têketina hesabê lazim e.': ('Bu video için hesap girişi gerekiyor.', 'This video requires signing in.'),
}

# Zazakî (Kirmanckî) û Soranî — bi heman mifteyên Kurmancî
DIQ = {
    "daxistina bilez": "ronayîşo bilez",
    "➕  Lînka nû": "➕  Girêyo newe", "▶  Bidomîne": "▶  Dewam bike", "⏸  Rawestîne": "⏸  Vindarne",
    "🗑  Jê bibe": "🗑  Bestere", "📂  Peldank": "📂  Klasor", "⏯  Hemûyan bidomîne": "⏯  Pêrine dewam bike",
    "⏹  Hemûyan rawestîne": "⏹  Pêrine vindarne", "⚙  Mîheng": "⚙  Eyarî",
    "Navê pelî": "Nameyê dosya", "Mezinahî": "Girdîye", "Pêşveçûn": "Qedîyayîş", "Lez": "Lez", "Dema mayî": "Wextê mendeyî", "Rewş": "Hal",
    "Daxistinekê hilbijêre": "Yew ronayîş weçîne",
    "Ducar bitikîne ji bo vekirina pelê qediyayî. Bişkoka rastê ya mişkê ji bo vebijarkên din.":
        "Seba akerdişê dosyaya qedîyaye di rey bitikne. Seba weçînayîşanê bînan tuşê raştî yê mişkî bitikne.",
    "Veke": "Ake", "Di peldankê de nîşan bide": "Klasor de bimocne", "Bidomîne": "Dewam bike", "Rawestîne": "Vindarne",
    "Ji serî dest pê bike": "Serra dest pê bike", "Lînkê kopî bike": "Girêyî kopya bike", "Jê bibe": "Bestere",
    "parçe": "parçe", "parçe bi hev re": "parçeyî pîya", "tê daxistin": "ronîyenê", "lez bi tevahî": "lezê pêroyî",
    "qediyan": "qedîyay", "bi tevahî": "pêro", "Ctrl+V: lînka di clipboardê de lê zêde bike": "Ctrl+V: girêyo ke clipboard de yo, de ke",
    "⚠ Server parçekirinê qebûl nake: bi yek parçeyê tê daxistin û piştî rawestandinê ji serî dest pê dike.":
        "⚠ Server parçekerdiş qebul nêkeno: bi yew parçe ronîyeno, eke vindarnî serra dest pê keno.",
    "Nehat vekirin:": "Akerdiş nêbî:",
    "{n} pel hîn tên daxistin. Rawestîne û derkeve?\n(Paşê ji cihê lê mabûn didomin.)":
        "{n} dosyayî hema ronîyenê. Vindarne û racne?\n(Badê cû cayê ke tede mendê ra dewam kenê.)",
    "Lînka nû": "Girêyo newe", "Lînk (URL)": "Girê (URL)", "Peldank": "Klasor", "Hejmara parçeyan": "Amarê parçeyan",
    "Paşê": "Badê cû", "⬇  Daxe": "⬇  Rone", "Agahî tên girtin…": "Melumatî yenê girewtene…",
    "parçekirin: erê ✔": "parçekerdiş: eya ✔", "server parçekirinê qebûl nake (1 parçe)": "server parçekerdiş qebul nêkeno (1 parçe)",
    "Lînkeke rast binivîse (bi http:// an https:// dest pê dike).": "Yew girêyo raşt binuse (bi http:// yan https:// dest pê keno).",
    "Nehat tomarkirin:": "Qeyd nêbî:", "{n} daxistin dê ji lîsteyê werin rakirin.": "{n} ronayîşî do lîste ra bêrê wedarnayene.",
    "Pelên qediyayî ji komputerê jî jê bibe": "Dosyayanê qedîyayan komputer ra zî bestere", "Betal": "Betal", "Mîheng": "Eyarî",
    "Peldanka daxistinan": "Klasorê ronayîşan", "Hejmara parçeyan ji bo her pelî (1–32)": "Her dosya rê amarê parçeyan (1–32)",
    "Çend pel bi hev re werin daxistin": "Çend dosyayî pîya bêrê ronayene",
    "Gava lînka pelekî kopî bikim, bixwe bipirse": "Wexto ke ez girêyê dosyayêk kopya kena, bixo bipers",
    "Daxistinên ji Chrome: berî daxistinê bipirse (navê pelî, peldank)": "Ronayîşê Chrome ra: verê ronayîşî bipers (nameyê dosya, klasor)",
    "Bi Windowsê re dest pê bike": "Pîya Windowsî dest pê bike", "Amade kir": "Hadre kerd", "Tomar bike": "Qeyd bike", "Ziman": "Ziwan",
    "Li bendê": "Pawitiş de", "Tê daxistin": "Ronîyeno", "Rawestiyayî": "Vindarîyaye", "Qediya": "Qedîya", "Xeletî": "Xeta",
    "Hin parçe neqediyan.": "Tayê parçeyî nêqedîyay.", "Girêdan qut bû.": "Girêdayîş birîya.",
    "Server parçe (Range) êdî qebûl nake.": "Server parçe (Range) nika qebul nêkeno.", "/ç": "/s",
    "🧩  Pêveka Chrome": "🧩  Pêvekê Chrome",
    "Pêveka Chrome saz bike": "Pêvekê Chrome bar bike",
    'Vîdeo daxe': 'Vîdeo rone',
    'Lîste tê girtin…': 'Lîste yena girewtene…',
    'Lîste nehat girtin': 'Lîste nêame girewtene',
    'Navê vîdeoyê': 'Nameyê vîdeoyî',
    'Dirêjî': 'Dergîye',
    'Hemû': 'Pêro',
    'Tu yek': 'Qet yew',
    'Kalîte': 'Kalîte',
    'Herî baş': 'Tewr baş',
    'Tenê deng (MP3)': 'Tena veng (MP3)',
    'Deng an vîdeo?': 'Veng yan vîdeo?',
    'Tu dixwazî çi daxî?': 'Ti wazenî çi ronî?',
    '🎵  Deng (MP3)': '🎵  Veng (MP3)',
    '🎬  Vîdeo': '🎬  Vîdeo',
    'Cara ewil amûr tên daxistin:': 'Rey verêne hacetî yenê ronayene:',
    '{n} ji {m} vîdeoyan hilbijartî': '{m} vîdeoyan ra {n} weçînaye',
    'Tu vîdeo nehat dîtin.': 'Qet vîdeo nêame dîyene.',
    'Nehat daxistin.': 'Nêame ronayene.',
    'yt-dlp nehat dîtin.': 'yt-dlp nêame dîyene.',
    'Pelê amûrê xera ye (SHA-256 ne rast e).': 'Dosyaya hacetî xerepîyaya (SHA-256 raşt nîya).',
    'Malper dixwaze piştrast bike ku tu ne robot î. Hinekî bisekine û dîsa biceribîne.': 'Sîte wazeno bizano ke ti robot nîyî. Tayê vinde û reyna biceribne.',
    'Ev vîdeo an kanal veşartî ye.': 'No vîdeo ya zî kanal nimite yo.',
    'TikTok lîsteya vê kanalê nade. Piştî demekê dîsa biceribîne.': 'TikTok lîsteya nê kanalî nêdano. Badê cû reyna biceribne.',
    'Di vê kanalê de vîdeo tune ne.': 'Nê kanalî de vîdeoyî çinê yê.',
    'Ev vîdeo êdî tune ye an li vir nayê dayîn.': 'No vîdeo êdî çin o ya zî tîya nêdîyeno.',
    'Ji bo vê vîdeoyê têketina hesabê lazim e.': 'Seba nê vîdeoyî cikewtişê hesabî lazim o.',
    'Chrome nehat dîtin: bi xwe veke.': 'Chrome nêame dîyene: ti bi xo ake.',
    'Di Chrome de li jor rastê li ⋮ bitikîne, paşê «Uzantılar» → «Uzantıları yönet» (Extensions → Manage extensions).': 'Chrome de, cor de raşt de ⋮ bitikne, badê cû «Uzantılar» → «Uzantıları yönet» (Extensions → Manage extensions).',
    'Li jor rastê «Geliştirici modu» (Developer mode) vebike.': 'Cor de raşt de «Geliştirici modu» (Developer mode) ake.',
    'Li jor çepê «Paketlenmemiş öğe yükle» (Load unpacked) bitikîne.': 'Cor de çep de «Paketlenmemiş öğe yükle» (Load unpacked) bitikne.',
    'Di paceya ku vedibe de Ctrl+V bike, Enter bike û «Klasör Seç» (Select Folder) bitikîne.': 'Pencereyo ke abeno, tede Ctrl+V bike, Enter bike û «Klasör Seç» (Select Folder) bitikne.',
    'Rêya peldankê hatiye kopîkirin:': 'Rayîrê klasorî kopya bî:',
    'Rêyê dîsa kopî bike': 'Rayîrî reyna kopya bike',
    'Hate kopîkirin': 'Kopya bî',
    'Qediya, bigire': 'Qedîya, racne',
}

CKB = {
    "daxistina bilez": "داگرتنی خێرا",
    "➕  Lînka nû": "➕  بەستەری نوێ", "▶  Bidomîne": "▶  بەردەوام بە", "⏸  Rawestîne": "⏸  ڕایبگرە",
    "🗑  Jê bibe": "🗑  سڕینەوە", "📂  Peldank": "📂  بوخچە", "⏯  Hemûyan bidomîne": "⏯  هەمووی بەردەوام بێت",
    "⏹  Hemûyan rawestîne": "⏹  هەمووی ڕابگرە", "⚙  Mîheng": "⚙  ڕێکخستنەکان",
    "Navê pelî": "ناوی پەڕگە", "Mezinahî": "قەبارە", "Pêşveçûn": "پێشکەوتن", "Lez": "خێرایی", "Dema mayî": "کاتی ماوە", "Rewş": "دۆخ",
    "Daxistinekê hilbijêre": "داگرتنێک هەڵبژێرە",
    "Ducar bitikîne ji bo vekirina pelê qediyayî. Bişkoka rastê ya mişkê ji bo vebijarkên din.":
        "بۆ کردنەوەی پەڕگەی تەواوبوو دوو جار کرتە بکە. بۆ هەڵبژاردنی زیاتر کرتەی ڕاست بکە.",
    "Veke": "بیکەرەوە", "Di peldankê de nîşan bide": "لە بوخچەدا نیشانی بدە", "Bidomîne": "بەردەوام بە", "Rawestîne": "ڕایبگرە",
    "Ji serî dest pê bike": "لە سەرەتاوە دەست پێبکەرەوە", "Lînkê kopî bike": "بەستەرەکە کۆپی بکە", "Jê bibe": "بیسڕەوە",
    "parçe": "بەش", "parçe bi hev re": "بەش پێکەوە", "tê daxistin": "دادەگیرێن", "lez bi tevahî": "خێرایی گشتی",
    "qediyan": "تەواو بوون", "bi tevahî": "کۆی گشتی", "Ctrl+V: lînka di clipboardê de lê zêde bike": "Ctrl+V: بەستەری ناو کلیپبۆرد زیاد بکە",
    "⚠ Server parçekirinê qebûl nake: bi yek parçeyê tê daxistin û piştî rawestandinê ji serî dest pê dike.":
        "⚠ ڕاژەکار دابەشکردن قبووڵ ناکات: بە یەک بەش دادەگیرێت و دوای ڕاگرتن لە سەرەتاوە دەست پێدەکاتەوە.",
    "Nehat vekirin:": "نەکرایەوە:",
    "{n} pel hîn tên daxistin. Rawestîne û derkeve?\n(Paşê ji cihê lê mabûn didomin.)":
        "{n} پەڕگە هێشتا دادەگیرێن. ڕایانبگرم و دەربچم؟\n(دواتر لەو شوێنەی ڕاوەستابوون بەردەوام دەبن.)",
    "Lînka nû": "بەستەری نوێ", "Lînk (URL)": "بەستەر (URL)", "Peldank": "بوخچە", "Hejmara parçeyan": "ژمارەی بەشەکان",
    "Paşê": "دواتر", "⬇  Daxe": "⬇  دایبگرە", "Agahî tên girtin…": "زانیاری وەردەگیرێت…",
    "parçekirin: erê ✔": "دابەشکردن: بەڵێ ✔", "server parçekirinê qebûl nake (1 parçe)": "ڕاژەکار دابەشکردن قبووڵ ناکات (1 بەش)",
    "Lînkeke rast binivîse (bi http:// an https:// dest pê dike).": "بەستەرێکی دروست بنووسە (بە http:// یان https:// دەست پێدەکات).",
    "Nehat tomarkirin:": "پاشەکەوت نەکرا:", "{n} daxistin dê ji lîsteyê werin rakirin.": "{n} داگرتن لە لیستەکە لادەبرێن.",
    "Pelên qediyayî ji komputerê jî jê bibe": "پەڕگە تەواوبووەکان لە کۆمپیوتەریش بسڕەوە", "Betal": "پاشگەزبوونەوە", "Mîheng": "ڕێکخستنەکان",
    "Peldanka daxistinan": "بوخچەی داگرتنەکان", "Hejmara parçeyan ji bo her pelî (1–32)": "ژمارەی بەشەکان بۆ هەر پەڕگەیەک (1–32)",
    "Çend pel bi hev re werin daxistin": "چەند پەڕگە پێکەوە دابگیرێن",
    "Gava lînka pelekî kopî bikim, bixwe bipirse": "کاتێک بەستەری پەڕگەیەک کۆپی دەکەم، خۆکارانە بپرسە",
    "Daxistinên ji Chrome: berî daxistinê bipirse (navê pelî, peldank)": "داگرتنەکانی Chrome: پێش داگرتن بپرسە (ناوی پەڕگە، بوخچە)",
    "Bi Windowsê re dest pê bike": "لەگەڵ Windows دەست پێبکات", "Amade kir": "ئامادەکار", "Tomar bike": "پاشەکەوت بکە", "Ziman": "زمان",
    "Li bendê": "چاوەڕوان", "Tê daxistin": "دادەگیرێت", "Rawestiyayî": "ڕاگیراوە", "Qediya": "تەواو بوو", "Xeletî": "هەڵە",
    "Hin parçe neqediyan.": "هەندێک بەش تەواو نەبوون.", "Girêdan qut bû.": "پەیوەندی پچڕا.",
    "Server parçe (Range) êdî qebûl nake.": "ڕاژەکار ئیتر دابەشکردن قبووڵ ناکات.", "/ç": "/چ",
    "🧩  Pêveka Chrome": "🧩  پێوەکراوی Chrome",
    "Pêveka Chrome saz bike": "دامەزراندنی پێوەکراوی Chrome",
    'Vîdeo daxe': 'داگرتنی ڤیدیۆ',
    'Lîste tê girtin…': 'لیستەکە وەردەگیرێت…',
    'Lîste nehat girtin': 'لیستەکە وەرنەگیرا',
    'Navê vîdeoyê': 'ناوی ڤیدیۆ',
    'Dirêjî': 'ماوە',
    'Hemû': 'هەموو',
    'Tu yek': 'هیچ',
    'Kalîte': 'کوالێتی',
    'Herî baş': 'باشترین',
    'Tenê deng (MP3)': 'تەنها دەنگ (MP3)',
    'Deng an vîdeo?': 'دەنگ یان ڤیدیۆ؟',
    'Tu dixwazî çi daxî?': 'دەتەوێت چی دابگریت؟',
    '🎵  Deng (MP3)': '🎵  دەنگ (MP3)',
    '🎬  Vîdeo': '🎬  ڤیدیۆ',
    'Cara ewil amûr tên daxistin:': 'یەکەم جار ئامرازەکان دادەگیرێن:',
    '{n} ji {m} vîdeoyan hilbijartî': '{n} لە {m} ڤیدیۆ هەڵبژێردراوە',
    'Tu vîdeo nehat dîtin.': 'هیچ ڤیدیۆیەک نەدۆزرایەوە.',
    'Nehat daxistin.': 'دانەگیرا.',
    'yt-dlp nehat dîtin.': 'yt-dlp نەدۆزرایەوە.',
    'Pelê amûrê xera ye (SHA-256 ne rast e).': 'پەڕگەی ئامرازەکە تێکچووە (SHA-256 دروست نییە).',
    'Malper dixwaze piştrast bike ku tu ne robot î. Hinekî bisekine û dîsa biceribîne.': 'ماڵپەڕەکە دەیەوێت دڵنیا بێت کە ڕۆبۆت نیت. کەمێک چاوەڕێ بکە و دووبارە هەوڵ بدەوە.',
    'Ev vîdeo an kanal veşartî ye.': 'ئەم ڤیدیۆیە یان کەناڵە تایبەتە.',
    'TikTok lîsteya vê kanalê nade. Piştî demekê dîsa biceribîne.': 'TikTok لیستی ئەم کەناڵە نادات. دواتر دووبارە هەوڵ بدەوە.',
    'Di vê kanalê de vîdeo tune ne.': 'لەم کەناڵەدا ڤیدیۆ نییە.',
    'Ev vîdeo êdî tune ye an li vir nayê dayîn.': 'ئەم ڤیدیۆیە چیتر نییە یان لێرە بەردەست نییە.',
    'Ji bo vê vîdeoyê têketina hesabê lazim e.': 'بۆ ئەم ڤیدیۆیە چوونەژوورەوەی هەژمار پێویستە.',
    'Chrome nehat dîtin: bi xwe veke.': 'Chrome نەدۆزرایەوە: خۆت بیکەرەوە.',
    'Di Chrome de li jor rastê li ⋮ bitikîne, paşê «Uzantılar» → «Uzantıları yönet» (Extensions → Manage extensions).': 'لە Chrome، لە سەرەوەی لای ڕاست کرتە لە ⋮ بکە، پاشان «Uzantılar» ← «Uzantıları yönet» (Extensions ← Manage extensions).',
    'Li jor rastê «Geliştirici modu» (Developer mode) vebike.': 'لە سەرەوەی لای ڕاست «Geliştirici modu» (Developer mode) چالاک بکە.',
    'Li jor çepê «Paketlenmemiş öğe yükle» (Load unpacked) bitikîne.': 'لە سەرەوەی لای چەپ کرتە لە «Paketlenmemiş öğe yükle» (Load unpacked) بکە.',
    'Di paceya ku vedibe de Ctrl+V bike, Enter bike û «Klasör Seç» (Select Folder) bitikîne.': 'لەو پەنجەرەیەی دەکرێتەوە Ctrl+V بکە، Enter بکە و کرتە لە «Klasör Seç» (Select Folder) بکە.',
    'Rêya peldankê hatiye kopîkirin:': 'ڕێڕەوی بوخچەکە کۆپی کراوە:',
    'Rêyê dîsa kopî bike': 'ڕێڕەوەکە دووبارە کۆپی بکە',
    'Hate kopîkirin': 'کۆپی کرا',
    'Qediya, bigire': 'تەواو بوو، دایبخە',
}

_I = {"tr": 0, "en": 1}


def L(s, **kw):
    """Nivîsa Kurmancî wergerîne zimanê hilbijartî."""
    if lang in _I:
        v = T.get(s)
        if v:
            s = v[_I[lang]]
    elif lang == "diq":
        s = DIQ.get(s, s)
    elif lang == "ckb":
        s = CKB.get(s, s)
    return s.format(**kw) if kw else s


def fmt_time(s):
    if s is None:
        return ""
    s = int(s)
    h, m, x = {"ku": ("st", "dq", "ç"), "diq": ("st", "dq", "sn"), "ckb": ("کاتژمێر", "خولەک", "چرکە"),
               "tr": ("sa", "dk", "sn"), "en": ("h", "m", "s")}[lang]
    if s >= 3600:
        return f"{s // 3600} {h} {s % 3600 // 60} {m}"
    if s >= 60:
        return f"{s // 60} {m} {s % 60} {x}"
    return f"{s} {x}"


def err(e):
    """Xeletiyên motorê: pêşgira Kurmancî wergerîne."""
    pre = {"Server:": {"tr": "Sunucu:", "en": "Server:", "diq": "Server:", "ckb": "ڕاژەکار:"},
           "Girêdan:": {"tr": "Bağlantı:", "en": "Connection:", "diq": "Girêdayîş:", "ckb": "پەیوەندی:"}}
    for k, v in pre.items():
        if e.startswith(k) and lang in v:
            return v[lang] + e[len(k):]
    return L(e)
