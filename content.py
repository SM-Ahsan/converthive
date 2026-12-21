# -*- coding: utf-8 -*-
"""Tool catalogue + copy for ConvertHive. build.py turns this into static pages."""

CATS = {
    'image':  dict(slug='image-tools',    name='Image',                 title='Free Image Converters & Tools',      icon='image',
                   blurb='Convert, compress and resize images in your browser. HEIC to JPG, WebP to PNG, PNG to JPG, image to PDF and more.',
                   pain='Photos that will not open, websites that reject your file type, images too big to email: fix them here without installing anything.'),
    'pdf':    dict(slug='pdf-tools',      name='PDF',                   title='Free PDF Tools: Merge, Split, Compress',        icon='pdf',
                   blurb='Merge, split, compress, rotate and convert PDFs privately. Nothing is uploaded, so contracts and IDs stay on your device.',
                   pain='Most PDF sites upload your documents to a server. These tools run on your device, so sensitive files stay private.'),
    'doc':    dict(slug='document-tools', name='Documents',             title='Free Document Converters',           icon='doc',
                   blurb='Word to HTML, Markdown to HTML, HTML to Markdown and plain text converters that run locally.',
                   pain='Clean up document formats without pasting private text into a random website.'),
    'data':   dict(slug='data-tools',     name='Data & Developer',      title='Free CSV, JSON, Excel & YAML Converters',      icon='data',
                   blurb='CSV, JSON, Excel, XML and YAML converters with proper Excel-safe encoding. Paste text or drop a file.',
                   pain='Garbled characters in Excel, lost leading zeros, broken JSON: these converters handle the edge cases that bite.'),
    'audio':  dict(slug='audio-tools',    name='Audio & Video',         title='Free Audio Converters: MP3, WAV & More',    icon='audio',
                   blurb='Convert audio to MP3 or WAV and pull the soundtrack out of MP4, MOV and WebM videos without uploading anything.',
                   pain='Get the audio you need without sending recordings, voice memos or videos to anyone else’s server.'),
    'util':   dict(slug='utility-tools',  name='Archive & Utilities',   title='Free ZIP, QR Code & Base64 Tools',  icon='util',
                   blurb='Create and extract ZIP files, generate QR codes, encode Base64 and more. Fast, free and private.',
                   pain='Small everyday jobs that usually need an app or an ad-filled website.'),
}

# ---- format facts (used to write unique, useful copy per conversion) ----
F = {
 'jpg':  dict(l='JPG', full='JPEG image', lossy=True,
   what='JPG (JPEG) is the most widely supported photo format. It uses lossy compression to keep photos small.',
   pain='JPG has no transparency and re-saving it repeatedly slowly degrades quality.',
   gain='JPG opens everywhere: every phone, browser, email client, print shop and upload form accepts it.',
   tip='Use 85–92% quality for photos: the file is far smaller and the difference is invisible to the eye.'),
 'png':  dict(l='PNG', full='PNG image', lossy=False,
   what='PNG is a lossless image format with full transparency support, ideal for screenshots, logos and graphics.',
   pain='PNG files of photos are often huge and slow to email or upload.',
   gain='PNG keeps every pixel exactly as it is and supports transparent backgrounds, which makes it ideal for logos, screenshots and editing.',
   tip='If your image has a transparent background, PNG keeps it; JPG fills it with a solid colour.'),
 'webp': dict(l='WebP', full='WebP image', lossy=True,
   what='WebP is Google’s modern image format that is typically 25–35% smaller than JPG or PNG at similar quality.',
   pain='Many editors, older apps, print services and upload forms still reject WebP files, and saving one from a website often gives you a WebP you cannot use.',
   gain='WebP makes web pages load faster because the images are smaller, which helps Core Web Vitals and SEO.',
   tip='For websites, 80–85% quality WebP is usually the sweet spot for size versus clarity.'),
 'heic': dict(l='HEIC', full='HEIC image (iPhone photo)', lossy=True,
   what='HEIC is the default photo format on iPhones. It stores the same quality as JPG in roughly half the space.',
   pain='HEIC photos will not open in many Windows apps, web forms, Android galleries or older software, and sending one often fails.',
   gain='Converting means everyone you share with can actually open the photo.',
   tip='To avoid the problem at the source on iPhone: Settings → Camera → Formats → Most Compatible.'),
 'svg':  dict(l='SVG', full='SVG vector image', lossy=False,
   what='SVG is a vector format made of shapes and paths, so it stays sharp at any size.',
   pain='Social networks, slide software, email signatures and many upload forms do not accept SVG.',
   gain='A raster copy works anywhere an image is accepted, at the exact pixel size you choose.',
   tip='Export at 2× the size you need for sharp results on high-density (Retina) screens.'),
 'bmp':  dict(l='BMP', full='BMP image', lossy=False,
   what='BMP is an old, uncompressed Windows bitmap format that creates very large files.',
   pain='BMP files are enormous, often 10–20× larger than they need to be, and web apps frequently reject them.',
   gain='A compressed format cuts the size dramatically while keeping the picture identical to the eye.',
   tip='Choose PNG when you need a pixel-perfect copy, or JPG when you want the smallest file.'),
 'gif':  dict(l='GIF', full='GIF image', lossy=False,
   what='GIF is a limited 256-colour format best known for short looping animations.',
   pain='GIFs are limited to 256 colours, so photos look banded and file sizes are large.',
   gain='Extracting a still gives you a full-colour image you can edit or upload.',
   tip='Animated GIFs convert using their first frame.'),
 'avif': dict(l='AVIF', full='AVIF image', lossy=True,
   what='AVIF is a next-generation image format with excellent compression, used increasingly on modern websites.',
   pain='AVIF is not supported by many editors, older operating systems or upload forms.',
   gain='A JPG or PNG copy opens everywhere.',
   tip='Your browser must support AVIF to read these files; recent Chrome, Edge, Firefox and Safari do.'),
 'jfif': dict(l='JFIF', full='JFIF image', lossy=True,
   what='JFIF is a JPEG variant that some Windows tools and websites save with a .jfif extension.',
   pain='Many sites and apps do not recognise the .jfif extension, so uploads fail even though it is a normal photo.',
   gain='A standard .jpg file is accepted everywhere.',
   tip='This is the quickest fix for “file type not supported” errors on .jfif downloads.'),
 'ico':  dict(l='ICO', full='ICO icon', lossy=False,
   what='ICO is the Windows icon format, and the classic favicon format for websites.',
   pain='Websites and Windows apps need a multi-size .ico file, which most image editors cannot export.',
   gain='One .ico file with several sizes (16 to 256 px) covers browser tabs, shortcuts and high-density screens.',
   tip='Start from a square PNG at 256×256 or larger for the sharpest icon.'),
 'pdf':  dict(l='PDF', full='PDF document', lossy=False,
   what='PDF is the universal document format that looks the same on every device.',
   pain='PDFs are hard to edit, hard to shrink and hard to turn into other formats.',
   gain='A PDF keeps layout intact and is accepted by almost every portal, employer, school and government form.',
   tip='Keep your original files: PDFs are great for sharing, not for editing.'),
 'docx': dict(l='DOCX', full='Word document', lossy=False,
   what='DOCX is the Microsoft Word document format.',
   pain='Word files are tied to office software and carry formatting you may not want on the web.',
   gain='Converting makes the content portable.',
   tip='Complex layouts like text boxes may need a quick tidy after conversion.'),
 'txt':  dict(l='TXT', full='plain text file', lossy=False,
   what='TXT is plain text with no formatting that opens in any app.',
   pain='Formatted documents are heavy when you only need the words.',
   gain='Plain text is lightweight, searchable and works in every editor and script.',
   tip='Plain text drops images and styling, so it is best for copy, notes and data pipelines.'),
 'html': dict(l='HTML', full='HTML page', lossy=False,
   what='HTML is the markup language of web pages.',
   pain='Copying content out of HTML often drags messy tags and styles with it.',
   gain='HTML can be published straight to a website or pasted into a CMS or email template.',
   tip='Use the “fragment only” option when you plan to paste the result into an existing page.'),
 'md':   dict(l='Markdown', full='Markdown file', lossy=False,
   what='Markdown is a lightweight plain-text format used by GitHub, documentation sites, note apps and static site generators.',
   pain='Writing HTML by hand is slow and noisy.',
   gain='Markdown is clean, readable and easy to version in Git.',
   tip='GitHub-flavoured Markdown tables and code fences are supported.'),
 'csv':  dict(l='CSV', full='CSV file', lossy=False,
   what='CSV is a plain-text table format that nearly every spreadsheet, database and analytics tool can import.',
   pain='CSV has no types or sheets, and Excel often mangles encoding, delimiters and leading zeros.',
   gain='CSV imports into almost anything, from Excel and Google Sheets to databases and BI tools.',
   tip='If Excel shows strange characters, keep the “Excel-safe UTF-8” option switched on.'),
 'json': dict(l='JSON', full='JSON data', lossy=False,
   what='JSON is the standard data format of web APIs and modern apps.',
   pain='Raw JSON is hard to read in a spreadsheet and hard to hand-edit without breaking.',
   gain='JSON preserves structure, numbers and nesting, so developers and APIs can use it directly.',
   tip='Paste JSON Lines (one object per line) and it is detected automatically.'),
 'xlsx': dict(l='XLSX', full='Excel workbook', lossy=False,
   what='XLSX is the modern Microsoft Excel workbook format that supports sheets, formulas and formatting.',
   pain='Spreadsheets cannot be used directly by scripts and many web tools.',
   gain='XLSX opens in Excel, Google Sheets, Numbers and LibreOffice with proper columns and number types.',
   tip='Values are converted; formulas are kept as their calculated results.'),
 'xls':  dict(l='XLS', full='legacy Excel file', lossy=False,
   what='XLS is the older Excel 97–2003 binary format.',
   pain='Modern tools, Google Sheets imports and many online systems no longer accept old .xls files.',
   gain='XLSX is smaller, safer (no legacy macros), and supported everywhere.',
   tip='Keep a backup of the original if it contains macros, which are not carried over.'),
 'yaml': dict(l='YAML', full='YAML file', lossy=False,
   what='YAML is a human-friendly data format used for config files such as Docker Compose, Kubernetes and GitHub Actions.',
   pain='YAML is whitespace-sensitive, so hand-editing easily breaks it.',
   gain='YAML is easier to read and comment than JSON.',
   tip='Indentation matters in YAML; this tool writes clean two-space indentation.'),
 'xml':  dict(l='XML', full='XML file', lossy=False,
   what='XML is a verbose, tag-based data format found in feeds, sitemaps, SOAP APIs and enterprise systems.',
   pain='XML is bulky and awkward to use in modern JavaScript or Python code.',
   gain='JSON is lighter and maps directly onto objects and arrays.',
   tip='Attributes are written with an @ prefix and text with #text so nothing is lost.'),
 'mp3':  dict(l='MP3', full='MP3 audio', lossy=True,
   what='MP3 is the most compatible audio format in the world.',
   pain='Lossless and phone formats like WAV, M4A or FLAC are big or not supported by every device.',
   gain='MP3 plays on every phone, car stereo, speaker and editing app, and is typically 10× smaller than WAV.',
   tip='128 kbps is fine for speech; use 192–320 kbps for music.'),
 'wav':  dict(l='WAV', full='WAV audio', lossy=False,
   what='WAV is an uncompressed audio format used in editing and production.',
   pain='MP3 is lossy and some editing, sampling and broadcast tools want uncompressed audio.',
   gain='WAV is lossless and universally accepted by audio software.',
   tip='WAV files are large: about 10 MB per minute of stereo audio.'),
 'm4a':  dict(l='M4A', full='M4A audio', lossy=True,
   what='M4A is Apple’s AAC audio format, used for iPhone Voice Memos, iTunes purchases and many podcasts.',
   pain='Some players, car stereos, editors and upload forms do not accept M4A.',
   gain='MP3 plays on virtually everything.',
   tip='Voice Memos exports as M4A, so convert those to MP3 before sharing with non-Apple users.'),
 'ogg':  dict(l='OGG', full='OGG audio', lossy=True,
   what='OGG is an open audio format often used in games and Linux apps.',
   pain='Many phones and editors cannot open OGG files.',
   gain='MP3 is compatible with nearly every device.',
   tip='Browser support for OGG decoding is best in Chrome, Edge and Firefox.'),
 'flac': dict(l='FLAC', full='FLAC audio', lossy=False,
   what='FLAC is a lossless compressed audio format favoured by audiophiles.',
   pain='FLAC files are large and many phones and car stereos cannot play them.',
   gain='MP3 is far smaller and plays everywhere.',
   tip='Keep your FLAC originals and use the MP3 copies for phones and sharing.'),
 'mp4':  dict(l='MP4', full='MP4 video', lossy=True,
   what='MP4 is the most common video format.',
   pain='You only need the audio, such as a song, lecture, interview or podcast, not the whole video file.',
   gain='Extracting audio gives a small MP3 you can play in the background or share easily.',
   tip='Make sure you have the right to use the audio you extract.'),
 'mov':  dict(l='MOV', full='MOV video', lossy=True,
   what='MOV is Apple’s QuickTime video format, used by iPhones and Macs.',
   pain='iPhone videos are huge when you only need the sound.',
   gain='An MP3 is tiny and shareable.',
   tip='Safari and Chrome on Mac decode MOV audio best.'),
 'webm': dict(l='WebM', full='WebM video', lossy=True,
   what='WebM is an open video format used by browsers, screen recorders and YouTube downloads.',
   pain='WebM audio is awkward to use outside browsers.',
   gain='MP3 is universal.',
   tip='Chrome, Edge and Firefox decode WebM audio reliably.'),
}

def fl(k):
    return F[k]['l']

# ---------------- option helpers ----------------
def Q(d=90, label='Quality', hint=None):
    return dict(id='quality', label=label, type='range', min=10, max=100, default=d, unit='%', hint=hint)
def SEL(id, label, choices, default, hint=None, showIf=None):
    o = dict(id=id, label=label, type='select', choices=choices, default=default)
    if hint: o['hint'] = hint
    if showIf: o['showIf'] = showIf
    return o
def CHK(id, label, default=True, hint=None):
    o = dict(id=id, label=label, type='checkbox', default=default)
    if hint: o['hint'] = hint
    return o
def NUM(id, label, default='', placeholder='', hint=None, min=None, max=None, showIf=None):
    o = dict(id=id, label=label, type='number', default=default, placeholder=placeholder)
    if hint: o['hint'] = hint
    if min is not None: o['min'] = min
    if max is not None: o['max'] = max
    if showIf: o['showIf'] = showIf
    return o
def TXT(id, label, default='', placeholder='', hint=None, showIf=None):
    o = dict(id=id, label=label, type='text', default=default, placeholder=placeholder)
    if hint: o['hint'] = hint
    if showIf: o['showIf'] = showIf
    return o
BG = dict(id='bg', label='Background for transparent areas', type='color', default='#ffffff', hint='JPG cannot be transparent, so transparent pixels become this colour.')
MAXW = NUM('maxw', 'Max width (px)', '', 'Keep original', 'Optional. Shrink large images while converting.')
DELIM = SEL('delim', 'Delimiter', [['auto', 'Auto-detect'], [',', 'Comma ,'], [';', 'Semicolon ;'], ['tab', 'Tab'], ['|', 'Pipe |']], 'auto')

TOOLS = []
def add(**k):
    k.setdefault('multi', True); k.setdefault('combine', False); k.setdefault('mode', 'file')
    k.setdefault('opts', []); k.setdefault('params', {}); k.setdefault('faq', []); k.setdefault('uses', [])
    k.setdefault('steps', None); k.setdefault('kw', ''); k.setdefault('new', False); k.setdefault('showDelta', False)
    k.setdefault('to', None); k.setdefault('frm', None); k.setdefault('paste', False); k.setdefault('related', [])
    TOOLS.append(k)

ACC = {'jpg': '.jpg,.jpeg,.jfif,.jpe', 'png': '.png', 'webp': '.webp', 'heic': '.heic,.heif', 'svg': '.svg', 'bmp': '.bmp',
       'gif': '.gif', 'avif': '.avif', 'jfif': '.jfif,.jpg,.jpeg'}
OUTMIME = {'jpg': ('image/jpeg', 'jpg'), 'png': ('image/png', 'png'), 'webp': ('image/webp', 'webp')}

def imgconv(f, t, kw='', faq=None, why=None, uses=None, new=False):
    opts = []
    if f == 'svg':
        opts.append(NUM('width', 'Output width (px)', '2048', '2048', 'SVGs scale without blur. Pick any size.'))
    if t in ('jpg', 'webp'):
        opts.append(Q(90 if t == 'jpg' else 85))
    if t == 'jpg' and f != 'jfif':
        opts.append(BG)
    if f != 'svg':
        opts.append(MAXW)
    mime, ext = OUTMIME[t]
    add(slug=f'{f}-to-{t}', cat='image', frm=f, to=t, h1=f'{fl(f)} to {fl(t)} Converter', handler='img', accept=ACC[f],
        fromLabel=fl(f), cta=f'Convert to {fl(t)}', opts=opts, params=dict(mime=mime, extn=ext), paste=True,
        kw=kw, faq=faq or [], why=why, uses=uses or [], new=new)

# ================= IMAGE CONVERTERS =================
imgconv('heic', 'jpg', 'iphone photo convert heic to jpg windows free without losing quality',
  faq=[('How do I open HEIC photos on Windows?', 'Convert them to JPG with the tool above: drop your .heic files, press Convert and download standard JPGs that open in any Windows app. You can convert many photos at once and download them as a ZIP.'),
       ('Why are my iPhone photos saved as HEIC?', 'Since iOS 11, iPhones use HEIC (High Efficiency Image Format) by default because it keeps photo quality at about half the file size of JPG. You can switch the camera to “Most Compatible” in Settings → Camera → Formats to shoot JPG directly.')],
  why='Your iPhone saves photos as HEIC, and Windows, many websites, job portals and Android phones cannot open them. Converting HEIC to JPG takes seconds here, and your photos are never uploaded anywhere.')
imgconv('heic', 'png', 'convert heic to png transparent iphone')
imgconv('png', 'jpg', 'convert png to jpeg reduce size photo upload',
  faq=[('Why does my transparent PNG get a white background as a JPG?', 'JPG does not support transparency, so transparent areas must be filled with a colour. This tool uses white by default; change it with the background colour option.'),
       ('Will PNG to JPG make my file smaller?', 'Usually yes, often 70–90% smaller for photos and screenshots with gradients, because JPG uses lossy compression while PNG is lossless.')])
imgconv('jpg', 'png', 'convert jpeg to png lossless editing',
  faq=[('Does converting JPG to PNG improve quality?', 'No. A PNG made from a JPG cannot restore detail that JPG compression already removed. It simply stops further quality loss when you edit and re-save, and lets you work with transparency.')])
imgconv('webp', 'jpg', 'convert webp to jpg download image from website',
  faq=[('Why do images from websites download as WebP?', 'Many sites serve WebP because it is smaller and speeds up loading. When you save such an image you get a .webp file that many apps and upload forms do not accept. Converting to JPG fixes that.')])
imgconv('webp', 'png', 'convert webp to png transparent background')
imgconv('png', 'webp', 'convert png to webp website speed seo compress')
imgconv('jpg', 'webp', 'convert jpg to webp website speed core web vitals',
  faq=[('Will JPG to WebP improve my website speed?', 'Yes. WebP is typically 25–35% smaller than JPG at similar visual quality, which reduces page weight, improves Largest Contentful Paint and can help SEO.')])
imgconv('svg', 'png', 'convert svg to png high resolution transparent logo')
imgconv('svg', 'jpg', 'convert svg to jpg logo')
imgconv('bmp', 'jpg', 'convert bmp to jpg reduce size')
imgconv('bmp', 'png', 'convert bmp to png')
imgconv('gif', 'png', 'convert gif to png first frame still')
imgconv('gif', 'jpg', 'convert gif to jpg still frame')
imgconv('avif', 'jpg', 'convert avif to jpg open avif windows')
imgconv('avif', 'png', 'convert avif to png')
imgconv('jfif', 'jpg', 'jfif to jpg convert fix unsupported file type',
  faq=[('What is a JFIF file?', 'JFIF (JPEG File Interchange Format) is a standard JPEG file that some browsers and Windows tools save with the .jfif extension. It is still a JPEG, but many websites reject the extension. Converting gives you a regular .jpg.')])

add(slug='png-to-ico', cat='image', frm='png', to='ico', h1='PNG to ICO Converter (Favicon Generator)', handler='img2ico', accept='.png,.jpg,.jpeg,.webp,.svg',
    fromLabel='PNG', cta='Create ICO', multi=False, new=True, kw='favicon generator ico icon windows website',
    opts=[SEL('sizes', 'Icon sizes', [['16,32,48,64,128,256', 'All sizes (recommended)'], ['16,32,48', 'Favicon only: 16, 32, 48'], ['256', 'Single 256 px']], '16,32,48,64,128,256', 'One .ico file can bundle several sizes.')],
    faq=[('What size should a favicon be?', 'Browsers use 16×16 and 32×32 for tabs and 48×48 or larger for shortcuts. The “All sizes” option bundles 16 to 256 px in one file, so every context looks sharp.')],
    why='Websites and Windows shortcuts need a multi-size .ico file, and most image editors cannot export one. Drop a square PNG and get a ready-to-use favicon.ico in one click.')

# ================= IMAGE TOOLS =================
for lim, label in [(100, '100KB'), (200, '200KB'), (500, '500KB'), (50, '50KB')]:
    add(slug=f'compress-image-to-{lim}kb', cat='image', frm='jpg', to='jpg', h1=f'Compress Image to {label}', handler='imgcompress',
        accept='.jpg,.jpeg,.png,.webp,.heic,.heif,.avif,.bmp,.gif', fromLabel='image', cta=f'Compress to {label}', showDelta=True, new=True, paste=True,
        params=dict(targetKB=lim, format='same'),
        opts=[SEL('format', 'Output format', [['same', 'Automatic (best for your file)'], ['image/jpeg', 'JPG'], ['image/webp', 'WebP']], 'same')],
        kw=f'reduce image size to {lim}kb compress photo form upload passport signature resize kb',
        why=f'Government portals, job applications, exam forms and email systems often demand images under {label}. This tool automatically finds the highest quality that still fits under {lim} KB, and shrinks the dimensions only if it has to.',
        uses=[f'Upload photos and signatures to forms with a {label} limit', 'Keep emails under attachment limits', 'Speed up web pages by shrinking hero images'],
        faq=[(f'How do I reduce an image to {label}?', f'Drop your image above and press Compress to {label}. The tool tries different quality levels (and scales down if needed) until the file is as close to, and under, {lim} KB as possible, then you download it.'),
             (f'Will my image look bad at {label}?', f'It depends on the original. A phone photo shrinks to {label} with mild softening; small details can blur at 50 KB. Photos and signatures usually remain perfectly readable.')])
add(slug='compress-image', cat='image', frm='jpg', to='jpg', h1='Image Compressor', handler='imgcompress', accept='.jpg,.jpeg,.png,.webp,.heic,.heif,.avif,.bmp,.gif',
    fromLabel='image', cta='Compress images', showDelta=True, paste=True, kw='compress jpg png reduce photo size lossless smaller email upload tinypng alternative',
    opts=[Q(75, 'Quality', 'Lower = smaller file. 70–80% is the sweet spot for most photos.'), SEL('format', 'Output format', [['same', 'Automatic'], ['image/jpeg', 'JPG'], ['image/webp', 'WebP']], 'same'), MAXW],
    why='Big photos slow down websites, fill your storage and get rejected by email. Compress JPG, PNG and WebP images in bulk, see exactly how much you saved, and keep your pictures private.',
    uses=['Shrink phone photos before emailing or messaging', 'Speed up your website and improve Core Web Vitals', 'Free up space without opening an editor'],
    faq=[('How can I compress an image without losing quality?', 'Use 75–85% quality and WebP or JPG output. At those levels the loss is practically invisible but files are often 60–80% smaller. If you need an exact size, use our “compress to 100KB / 200KB” tools.')])
add(slug='resize-image', cat='image', frm='jpg', to='jpg', h1='Resize Image Online', handler='imgresize', accept='.jpg,.jpeg,.png,.webp,.heic,.heif,.avif,.bmp,.gif',
    fromLabel='image', cta='Resize images', paste=True, kw='resize photo pixels dimensions width height percent social media instagram youtube thumbnail',
    opts=[SEL('mode', 'Resize by', [['pixels', 'Pixels (width / height)'], ['percent', 'Percentage']], 'pixels'),
          NUM('width', 'Width (px)', '', 'e.g. 1080', showIf=['mode', 'pixels']), NUM('height', 'Height (px)', '', 'e.g. 1080', showIf=['mode', 'pixels']),
          SEL('keep', 'Keep aspect ratio', [['true', 'Yes (recommended)'], ['false', 'No, stretch to fit']], 'true', showIf=['mode', 'pixels']),
          NUM('percent', 'Percent of original', '50', '50', min=1, max=400, showIf=['mode', 'percent'])],
    why='Every platform wants a different image size. Set an exact width and height or a simple percentage, and get a perfectly sized image for Instagram, YouTube, forms or your website.',
    uses=['Hit exact pixel sizes for forms and marketplaces', 'Shrink photos for faster email and chat', 'Prepare thumbnails and social posts'],
    faq=[('How do I resize an image without stretching it?', 'Enter only a width or only a height and leave “Keep aspect ratio” on. The other side is calculated automatically so the picture is never distorted.')])
add(slug='remove-exif-data', cat='image', frm='jpg', to='jpg', h1='Remove EXIF Data from Photos', handler='imgstrip', accept='.jpg,.jpeg,.png,.webp,.heic,.heif',
    fromLabel='photo', cta='Remove metadata', new=True, paste=True, kw='strip metadata gps location privacy photo remove exif camera info',
    why='Photos can silently carry your GPS location, phone model and timestamps. Strip all hidden metadata before posting or sharing a picture online. Because everything runs in your browser, the original never leaves your device.',
    uses=['Hide your home location before posting photos publicly', 'Remove camera and device details from product photos', 'Share images without leaking when and where they were taken'],
    faq=[('What is EXIF data?', 'EXIF is hidden metadata that cameras and phones embed in photos: GPS coordinates, date and time, device model, lens settings and sometimes a thumbnail. Anyone who downloads the original file can read it.'),
         ('Does removing EXIF reduce image quality?', 'The image is redrawn and re-saved at very high quality (95%), so the loss is imperceptible. The correct orientation is applied to the pixels, so the photo will not appear rotated.')])
add(slug='image-to-base64', cat='image', frm='png', to='base64', h1='Image to Base64 Converter', handler='img2b64', accept='.jpg,.jpeg,.png,.webp,.gif,.svg,.bmp,.ico,.avif',
    fromLabel='image', cta='Convert to Base64', new=True, kw='data uri base64 encode image html css embed',
    why='Embedding a small image directly in HTML, CSS or JSON saves an HTTP request. Get a ready-to-paste data URI (data:image/png;base64,…) from any image.',
    uses=['Inline small icons in CSS or HTML', 'Embed images in JSON or email templates', 'Send images through text-only APIs'],
    faq=[('When should I use Base64 images?', 'Use them for tiny assets (icons, 1–5 KB) where saving a network request helps. For larger images, Base64 adds about 33% size overhead and prevents caching, so normal files are better.')])
add(slug='base64-to-image', cat='image', frm='base64', to='png', h1='Base64 to Image Converter', handler='b642img', mode='text', textLabel='Paste your Base64 string or data URI',
    placeholder='data:image/png;base64,iVBORw0KGgo…', fromLabel='Base64', cta='Decode to image', multi=False, new=True, kw='decode base64 string to png jpg image file download data uri',
    sample='iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR4nGP4z8DwHwAFAAH/q842iQAAAABJRU5ErkJggg==',
    why='Got a long Base64 string from an API, database or HTML? Paste it here and download it as a real image file. The format (PNG, JPG, GIF, WebP, SVG or PDF) is detected automatically.',
    uses=['Inspect images returned by APIs', 'Recover images from data URIs in HTML or CSS', 'Debug Base64 payloads quickly'])
add(slug='jpg-to-pdf', cat='image', frm='jpg', to='pdf', h1='JPG to PDF Converter', handler='img2pdf', combine=True, accept='.jpg,.jpeg,.jfif,.png,.webp,.heic,.heif,.bmp,.gif,.avif',
    fromLabel='JPG', cta='Create PDF', paste=True, kw='convert jpeg photos to pdf combine multiple images into one pdf scan document',
    opts=[SEL('size', 'Page size', [['a4', 'A4'], ['letter', 'US Letter'], ['fit', 'Same as image (no margins)']], 'a4'), SEL('orient', 'Orientation', [['auto', 'Auto'], ['portrait', 'Portrait'], ['landscape', 'Landscape']], 'auto', showIf=['size', ['a4', 'letter']]),
          NUM('margin', 'Margin (mm)', '10', '10', min=0, max=50, showIf=['size', ['a4', 'letter']]), Q(90, 'Image quality')],
    why='Submitting photos of documents, receipts or IDs usually needs a single PDF. Add your JPGs, put them in order and get one tidy PDF. No upload, no watermark, no page limit.',
    uses=['Combine phone photos of documents into one PDF', 'Send receipts and forms that must be PDF', 'Turn a photo gallery into a printable file'],
    faq=[('How do I combine multiple JPGs into one PDF?', 'Select all your images at once (or add them one by one), check the order in the list, choose a page size and press Create PDF. Each image becomes one page of a single PDF.'),
         ('Will my photos be rotated correctly?', 'Yes. Phone photos carry an orientation tag, and this tool applies it, so pages come out the right way up.')])
add(slug='png-to-pdf', cat='image', frm='png', to='pdf', h1='PNG to PDF Converter', handler='img2pdf', combine=True, accept='.png,.jpg,.jpeg,.webp,.heic,.heif,.bmp,.gif,.avif',
    fromLabel='PNG', cta='Create PDF', paste=True, kw='convert png screenshots to pdf combine images',
    opts=[SEL('size', 'Page size', [['a4', 'A4'], ['letter', 'US Letter'], ['fit', 'Same as image (no margins)']], 'fit'), SEL('orient', 'Orientation', [['auto', 'Auto'], ['portrait', 'Portrait'], ['landscape', 'Landscape']], 'auto', showIf=['size', ['a4', 'letter']]),
          NUM('margin', 'Margin (mm)', '10', '10', min=0, max=50, showIf=['size', ['a4', 'letter']]), Q(92, 'Image quality')],
    why='Turn screenshots, scans and graphics into a single shareable PDF. Choose a page size or keep each page exactly the size of the image.',
    uses=['Bundle screenshots into a bug report or tutorial', 'Convert design exports for client review', 'Create one PDF from many scanned pages'])
add(slug='image-to-pdf', cat='image', frm='jpg', to='pdf', h1='Image to PDF Converter', handler='img2pdf', combine=True, accept='.jpg,.jpeg,.jfif,.png,.webp,.heic,.heif,.bmp,.gif,.avif',
    fromLabel='image', cta='Create PDF', paste=True, kw='photos to pdf multiple images one pdf iphone heic webp',
    opts=[SEL('size', 'Page size', [['a4', 'A4'], ['letter', 'US Letter'], ['fit', 'Same as image (no margins)']], 'a4'), SEL('orient', 'Orientation', [['auto', 'Auto'], ['portrait', 'Portrait'], ['landscape', 'Landscape']], 'auto', showIf=['size', ['a4', 'letter']]),
          NUM('margin', 'Margin (mm)', '10', '10', min=0, max=50, showIf=['size', ['a4', 'letter']]), Q(90, 'Image quality')],
    why='One tool for every image type: JPG, PNG, WebP, HEIC (iPhone), BMP, GIF and AVIF all go into a single PDF.',
    uses=['Mix iPhone HEIC photos and PNG screenshots in one PDF', 'Create portfolios, receipts packs and scanned booklets', 'Produce PDFs that meet upload requirements'])

# ================= PDF TOOLS =================
add(slug='merge-pdf', cat='pdf', frm='pdf', to='pdf', h1='Merge PDF Files', handler='pdfmerge', combine=True, accept='.pdf', fromLabel='PDF', cta='Merge PDFs',
    kw='combine pdf files into one join pdfs together unlimited free no watermark ilovepdf smallpdf alternative',
    why='Applications, invoices and reports often arrive as several PDFs, but the recipient wants one. Merge as many PDFs as you like in the order you choose. No sign-up, no page cap and no watermark, and your documents are never uploaded.',
    uses=['Combine an application form, ID and supporting documents', 'Join monthly invoices into one file', 'Assemble chapters or scans into a single document'],
    faq=[('How do I combine PDF files into one?', 'Add two or more PDFs, drag them into the order you want by removing and re-adding if needed, then press Merge PDFs. Pages are joined in the order shown in the list.'),
         ('Is there a limit on the number of PDFs I can merge?', 'No fixed limit. The only constraint is your device’s memory. Hundreds of normal PDFs merge fine on a laptop.')])
add(slug='split-pdf', cat='pdf', frm='pdf', to='pdf', h1='Split PDF into Pages', handler='pdfsplit', multi=False, accept='.pdf', fromLabel='PDF', cta='Split PDF',
    kw='separate pdf pages extract each page ranges divide pdf',
    opts=[SEL('mode', 'Split mode', [['each', 'Every page into its own PDF'], ['ranges', 'Custom page ranges (one file per range)']], 'each'),
          TXT('pages', 'Page ranges', '1-3, 4-6', '1-3, 4-6, 9', 'Each range becomes its own PDF. Use “8-” for page 8 to the end.', showIf=['mode', 'ranges'])],
    why='Need just the invoice from a 40-page statement, or each page as its own file? Split any PDF by page or by custom ranges in seconds, privately.',
    uses=['Pull individual pages out of long documents', 'Send only the relevant section to a colleague', 'Break scanned batches into separate files'],
    faq=[('How do I split a PDF into separate pages?', 'Add your PDF, choose “Every page into its own PDF” and press Split. You will get one file per page, downloadable together as a ZIP.')])
add(slug='extract-pdf-pages', cat='pdf', frm='pdf', to='pdf', h1='Extract Pages from PDF', handler='pdfextract', multi=False, accept='.pdf', fromLabel='PDF', cta='Extract pages',
    kw='extract specific pages from pdf save selected pages new pdf select pages',
    opts=[TXT('pages', 'Pages to keep', '1-3', 'e.g. 1-3, 5, 8-', 'Separate with commas. Use “8-” for page 8 to the end.')],
    why='Keep only the pages you need and drop the rest. Type page numbers or ranges and get one clean PDF.',
    uses=['Save one chapter from a large PDF', 'Share a single contract page', 'Cut cover pages and appendices'])
add(slug='delete-pdf-pages', cat='pdf', frm='pdf', to='pdf', h1='Delete Pages from PDF', handler='pdfdelete', multi=False, accept='.pdf', fromLabel='PDF', cta='Delete pages',
    kw='remove pages from pdf remove blank page pdf cut pages',
    opts=[TXT('pages', 'Pages to delete', '2', 'e.g. 2, 4-6', 'Separate with commas.')],
    why='Remove blank pages, confidential pages or irrelevant ones from a PDF. Enter the page numbers to delete and download the cleaned file.',
    uses=['Strip blank pages from scans', 'Remove a signature or ID page before sharing', 'Trim ads and cover sheets'])
add(slug='rotate-pdf', cat='pdf', frm='pdf', to='pdf', h1='Rotate PDF Pages', handler='pdfrotate', multi=False, accept='.pdf', fromLabel='PDF', cta='Rotate PDF',
    kw='rotate pdf pages permanently sideways upside down landscape portrait',
    opts=[SEL('angle', 'Rotate by', [['90', '90° clockwise'], ['180', '180°'], ['270', '90° counter-clockwise']], '90'), TXT('pages', 'Pages', 'all', 'all or 1-3, 5', 'Type “all” or specific pages.')],
    why='Scanned a document sideways or upside down? Rotate every page, or just selected pages, and save the fix permanently.',
    uses=['Fix sideways scans', 'Rotate only the landscape pages in a document', 'Make a PDF display correctly on any device'])
add(slug='add-page-numbers-to-pdf', cat='pdf', frm='pdf', to='pdf', h1='Add Page Numbers to PDF', handler='pdfnumbers', multi=False, accept='.pdf', fromLabel='PDF', cta='Add page numbers', new=True,
    kw='number pdf pages footer header page numbering bates',
    opts=[SEL('format', 'Format', [['n', '1, 2, 3'], ['page', 'Page 1, Page 2'], ['of', '1 / 10']], 'n'), SEL('pos', 'Horizontal position', [['center', 'Centre'], ['right', 'Right'], ['left', 'Left']], 'center'),
          SEL('vpos', 'Vertical position', [['bottom', 'Bottom'], ['top', 'Top']], 'bottom'), NUM('start', 'Start at', '1', '1', min=0), NUM('size', 'Font size (pt)', '11', '11', min=6, max=36)],
    why='Long reports, legal bundles and submissions need page numbers. Add them to any PDF in one step, with control over position, format and starting number.',
    uses=['Number pages of reports, theses and contracts', 'Create “Page X of Y” footers', 'Continue numbering from a specific page'])
add(slug='pdf-to-jpg', cat='pdf', frm='pdf', to='jpg', h1='PDF to JPG Converter', handler='pdf2img', multi=False, accept='.pdf', fromLabel='PDF', cta='Convert to JPG',
    kw='convert pdf pages to images high quality jpeg each page save pdf as picture',
    params=dict(mime='image/jpeg', extn='jpg'),
    opts=[SEL('dpi', 'Resolution', [['72', '72 DPI: small, for screens'], ['150', '150 DPI: standard'], ['300', '300 DPI: print quality']], '150'), Q(90), TXT('pages', 'Pages', 'all', 'all or 1-3, 5', 'Type “all” or specific pages.')],
    why='Share a PDF page as a picture, put it in a presentation, or post it online. Every page becomes a sharp JPG at the resolution you choose.',
    uses=['Turn slides or pages into images for social posts', 'Send a single page as a photo in chat apps', 'Use PDF pages inside presentations or web pages'],
    faq=[('How do I convert a PDF to JPG in high quality?', 'Choose 300 DPI and 90–100% quality for print-quality images, or 150 DPI for general screen use. Every page is saved as its own JPG; download them together as a ZIP.')])
add(slug='pdf-to-png', cat='pdf', frm='pdf', to='png', h1='PDF to PNG Converter', handler='pdf2img', multi=False, accept='.pdf', fromLabel='PDF', cta='Convert to PNG',
    kw='pdf to png lossless transparent images pages',
    params=dict(mime='image/png', extn='png'),
    opts=[SEL('dpi', 'Resolution', [['72', '72 DPI: small, for screens'], ['150', '150 DPI: standard'], ['300', '300 DPI: print quality']], '150'), CHK('transparent', 'Transparent background', False, 'Keep pages transparent where the PDF has no background.'), TXT('pages', 'Pages', 'all', 'all or 1-3, 5')],
    why='Get lossless, crisp PNG images from every page of a PDF, with optional transparency. Ideal for diagrams, slides and design work.',
    uses=['Extract diagrams and charts as crisp images', 'Create lossless previews of pages', 'Use pages with transparency in design tools'])
for lim, label in [(None, ''), (1, ' to 1MB'), (2, ' to 2MB')]:
    slug = 'compress-pdf' + ('' if lim is None else f'-to-{lim}mb')
    add(slug=slug, cat='pdf', frm='pdf', to='pdf', h1='Compress PDF' + label, handler='pdfcompress', multi=False, accept='.pdf', fromLabel='PDF', cta='Compress PDF' + label,
        showDelta=True, new=(lim is not None), params=dict(targetMB=lim) if lim else {},
        kw='reduce pdf file size email attachment too large shrink pdf under 1mb 2mb 5mb scanned pdf smaller',
        opts=([] if lim else [SEL('level', 'Compression level', [['quality', 'Recommended: best quality that still shrinks the file'], ['balanced', 'Balanced: smaller, still crisp'], ['small', 'Smaller: more image compression'], ['lossless', 'Lossless only: tidy the file, change nothing visible'], ['extreme', 'Smallest file: strongest image compression (text stays sharp)']], 'quality',
                                  'Text and vector graphics are never touched. Only the photos and scans inside the PDF are re-compressed, starting gently and stepping up only if the file would not shrink.')]),
        why=('PDFs bounce back from email and upload forms when they are too big. ' + (f'This tool tries progressively stronger settings until your file fits under {lim} MB.' if lim else 'Reduce the size of scans and photo-heavy PDFs while keeping text sharp and selectable. Only the images inside are optimised.') + ' Everything runs on your device, so confidential documents are never uploaded.'),
        uses=['Get under email and portal size limits', 'Shrink scanned documents by 70–90%', 'Share large reports faster'],
        faq=[('How do I compress a PDF to ' + (f'{lim}MB' if lim else 'a smaller size') + '?', 'Add your PDF and press Compress. ' + ('The tool tries several quality levels automatically until the file is under the limit, or as small as it can get without becoming unreadable.' if lim else 'Keep the default “Recommended” level: text and vector graphics stay exactly as they are and only the embedded photos or scans are re-compressed. “Smallest file” compresses the images harder for the biggest savings, but text always stays sharp and selectable.')),
             ('Will compressing make my PDF blurry?', 'Not at the default level. Text and vector graphics are never re-rendered; only the images inside the PDF are re-compressed at a high quality. Pages are never turned into pictures. At the strongest levels photos inside the PDF can look a little softer, but text stays sharp.'),
             ('Why did my PDF barely shrink?', 'A PDF that is mostly text, or whose images are already well compressed, is already close to its minimum size. Shrinking it further would mean lowering quality, so the tool keeps the original rather than make it worse.')])
add(slug='pdf-to-text', cat='pdf', frm='pdf', to='txt', h1='PDF to Text Converter', handler='pdf2txt', multi=True, accept='.pdf', fromLabel='PDF', cta='Extract text',
    kw='extract text from pdf copy text pdf to txt',
    opts=[CHK('markers', 'Add page markers', False, 'Insert “--- Page N ---” between pages.')],
    why='Copying text out of a PDF often breaks lines and loses paragraphs. This tool extracts the text page by page and rebuilds paragraphs so it is easy to reuse.',
    uses=['Pull quotes and data out of reports', 'Feed documents into other tools', 'Search long PDFs in a plain-text editor'],
    faq=[('Can it read scanned PDFs?', 'No. Scanned PDFs are pictures of text and need OCR (optical character recognition). If your PDF contains selectable text, this tool extracts it; otherwise it will tell you no text was found.')])
add(slug='pdf-to-word', cat='pdf', frm='pdf', to='docx', h1='PDF to Word Converter (Text)', handler='pdf2docx', multi=True, accept='.pdf', fromLabel='PDF', cta='Convert to Word',
    kw='convert pdf to docx editable word document',
    why='Need to edit the wording in a PDF? This converter rebuilds the text and paragraphs into an editable .docx file that opens in Word, Google Docs and LibreOffice. It is honest about its limits: it handles text, not complex layouts.',
    uses=['Reuse the wording from a PDF contract or report', 'Edit text-based PDFs in Word', 'Convert without uploading confidential files'],
    faq=[('Will it keep my layout, images and tables?', 'No. This converter keeps text and paragraphs and starts a new page for each PDF page, but does not reproduce images, columns or tables. For layout-perfect conversion, a desktop app or server-based converter is needed. This tool is best when you mainly want the words.')])
add(slug='txt-to-pdf', cat='pdf', frm='txt', to='pdf', h1='Text to PDF Converter', handler='txt2pdf', mode='both', multi=True, accept='.txt,.md,.csv,.log,.json,.xml,.yaml,.yml', fromLabel='text',
    cta='Create PDF', textLabel='Type or paste your text', placeholder='Paste your text here…', sample='Meeting notes\n\n- Review the roadmap\n- Confirm launch date\n- Assign owners',
    kw='convert text file to pdf notepad create pdf from text',
    opts=[SEL('font', 'Font', [['helvetica', 'Sans-serif (Helvetica)'], ['times', 'Serif (Times)'], ['courier', 'Monospace (Courier)']], 'helvetica'), NUM('size', 'Font size (pt)', '12', '12', min=6, max=40)],
    why='Turn notes, logs or any plain text into a clean, paginated A4 PDF with automatic line wrapping. Type directly or drop a .txt file.',
    uses=['Save notes or code snippets as PDF', 'Make a printable copy of a log file', 'Create a quick PDF without opening Word'],
    faq=[('Does it support emoji or non-Latin characters?', 'The built-in PDF fonts cover Western European characters. Characters outside that set, such as emoji, Chinese or Arabic, appear as “?”. For those scripts, print to PDF from your browser instead.')])

# ================= DOCUMENT TOOLS =================
add(slug='docx-to-html', cat='doc', frm='docx', to='html', h1='Word (DOCX) to HTML Converter', handler='docx2html', multi=True, accept='.docx', fromLabel='DOCX', cta='Convert to HTML',
    kw='convert word document to html clean web page docx online', opts=[CHK('fragment', 'Fragment only (no <html> wrapper)', False, 'Useful for pasting into a CMS.')],
    why='Publishing a Word document online usually means wrestling with messy markup. This converter produces clean, semantic HTML (headings, lists, tables, bold and links) ready for a website or CMS.',
    uses=['Publish Word articles to WordPress or any CMS', 'Create clean HTML email or web content', 'Extract formatted content without Microsoft’s bloat'])
add(slug='docx-to-text', cat='doc', frm='docx', to='txt', h1='Word (DOCX) to Text Converter', handler='docx2txt', multi=True, accept='.docx', fromLabel='DOCX', cta='Convert to text',
    kw='extract text from word document docx to txt plain text',
    why='Strip formatting from a Word document and keep just the words. Great for feeding text into tools, analysing content or pasting into plain editors.',
    uses=['Pull raw text from Word files', 'Prepare content for translation or analysis', 'Count words and search in a lightweight format'])
add(slug='markdown-to-html', cat='doc', frm='md', to='html', h1='Markdown to HTML Converter', handler='md2html', mode='both', multi=True, accept='.md,.markdown,.txt', fromLabel='Markdown',
    cta='Convert to HTML', textLabel='Paste your Markdown', placeholder='# Hello\n\nWrite **Markdown** here…', sample='# Hello, ConvertHive\n\nThis is **Markdown** with a [link](https://example.com).\n\n- Fast\n- Private\n- Free\n\n| Tool | Type |\n|------|------|\n| MD to HTML | Converter |',
    kw='md to html convert readme github flavored markdown online',
    opts=[CHK('fragment', 'Fragment only (no <html> wrapper)', False), CHK('breaks', 'Treat single line breaks as <br>', False)],
    why='Turn README files, notes and docs written in Markdown into HTML you can publish or email. GitHub-flavoured tables, code blocks and task lists are supported.',
    uses=['Publish README or docs as web pages', 'Generate HTML for newsletters and blogs', 'Preview how Markdown renders'])
add(slug='html-to-markdown', cat='doc', frm='html', to='md', h1='HTML to Markdown Converter', handler='html2md', mode='both', multi=True, accept='.html,.htm,.txt', fromLabel='HTML',
    cta='Convert to Markdown', textLabel='Paste your HTML', placeholder='<h1>Hello</h1><p>Paste <strong>HTML</strong> here…</p>', sample='<h1>Hello</h1>\n<p>This is <strong>HTML</strong> with a <a href="https://example.com">link</a>.</p>\n<ul><li>One</li><li>Two</li></ul>',
    kw='html to md convert web page to markdown clean notes obsidian notion',
    why='Moving web content into Markdown notes, docs or a static site? Paste HTML and get clean Markdown with headings, lists, links and code blocks. Scripts and styles are stripped out.',
    uses=['Save web articles into Obsidian, Notion or Git docs', 'Migrate old HTML content to Markdown', 'Clean up copied rich text'])

# ================= DATA TOOLS =================
add(slug='csv-to-json', cat='data', frm='csv', to='json', h1='CSV to JSON Converter', handler='csv2json', mode='both', multi=True, accept='.csv,.tsv,.txt', fromLabel='CSV',
    cta='Convert to JSON', textLabel='Paste CSV data', placeholder='name,age,city\nAda,36,London', sample='id,name,age,active,zip\n1,Ada Lovelace,36,true,00123\n2,Alan Turing,41,false,02138',
    kw='csv to json online array of objects convert spreadsheet data api',
    opts=[DELIM, SEL('indent', 'Output', [['2', 'Pretty (2 spaces)'], ['4', 'Pretty (4 spaces)'], ['min', 'Minified']], '2'), CHK('infer', 'Convert numbers and booleans', True, 'Leading zeros (like 00123) are preserved as text.'), CHK('headers', 'First row is a header', True)],
    why='Turn spreadsheet exports into JSON for APIs and apps. Delimiters are auto-detected, quoted fields and line breaks are handled properly, and leading zeros in IDs and ZIP codes are preserved.',
    uses=['Load CSV data into a JavaScript or Python app', 'Prepare sample data for API testing', 'Convert exports from Excel or Google Sheets'],
    faq=[('How do I keep leading zeros when converting CSV to JSON?', 'This converter only turns a value into a number when that is lossless. Values like 00123 stay as the text "00123", so ZIP codes, phone numbers and IDs are not corrupted.')])
add(slug='json-to-csv', cat='data', frm='json', to='csv', h1='JSON to CSV Converter', handler='json2csv', mode='both', multi=True, accept='.json,.jsonl,.ndjson,.txt', fromLabel='JSON',
    cta='Convert to CSV', textLabel='Paste your JSON', placeholder='[{"name":"Ada","age":36}]', sample='[\n  {"id": 1, "name": "Ada", "address": {"city": "London", "zip": "N1"}},\n  {"id": 2, "name": "Alan", "address": {"city": "Cambridge", "zip": "CB1"}}\n]',
    kw='json to csv excel flatten nested array of objects api response spreadsheet',
    opts=[SEL('delim', 'Delimiter', [[',', 'Comma ,'], [';', 'Semicolon ;'], ['tab', 'Tab']], ','), CHK('flatten', 'Flatten nested objects (address.city)', True), CHK('bom', 'Excel-safe UTF-8 (adds BOM)', True, 'Prevents garbled accents and symbols when opening in Excel.')],
    why='API responses and exports in JSON are hard to read in a spreadsheet. Convert arrays of objects to a clean CSV with proper columns, flattened nested fields and Excel-safe encoding, so special characters display correctly.',
    uses=['Open API data in Excel or Google Sheets', 'Share JSON data with non-developers', 'Import records into databases and CRMs'],
    faq=[('Why does my CSV show strange characters in Excel?', 'Excel guesses the encoding of CSV files and often gets UTF-8 wrong. Keeping “Excel-safe UTF-8” on adds a byte-order mark so accents, currency signs and non-Latin letters appear correctly.')])
add(slug='csv-to-excel', cat='data', frm='csv', to='xlsx', h1='CSV to Excel Converter', handler='csv2xlsx', mode='both', multi=True, accept='.csv,.tsv,.txt', fromLabel='CSV',
    cta='Convert to Excel', textLabel='Paste CSV data', placeholder='name,age\nAda,36', sample='product,price,qty\nWidget,9.99,10\nGadget,24.5,3',
    kw='csv to xlsx excel convert open csv in excel columns',
    opts=[DELIM, CHK('infer', 'Detect numbers and booleans', True)],
    why='Opening a CSV directly in Excel often crams everything into one column or mangles dates and characters. Convert it into a real .xlsx workbook with separate columns and proper number types.',
    uses=['Fix CSVs that open as one column', 'Hand clean spreadsheets to colleagues and clients', 'Prepare data for Excel formulas and pivots'])
add(slug='excel-to-csv', cat='data', frm='xlsx', to='csv', h1='Excel to CSV Converter', handler='xlsx2csv', multi=True, accept='.xlsx,.xls,.xlsm,.ods', fromLabel='Excel', cta='Convert to CSV',
    kw='xlsx to csv xls to csv export excel sheet as csv utf-8',
    opts=[SEL('delim', 'Delimiter', [[',', 'Comma ,'], [';', 'Semicolon ;'], ['tab', 'Tab']], ','), CHK('all', 'Export every sheet (one CSV each)', False), CHK('bom', 'Excel-safe UTF-8 (adds BOM)', True)],
    why='Many systems only import CSV. Convert any Excel workbook (XLSX, XLS, ODS) to CSV with the delimiter and encoding you need, one sheet or all sheets.',
    uses=['Import spreadsheet data into databases and CRMs', 'Export multiple sheets in one go', 'Share lightweight data files'])
add(slug='excel-to-json', cat='data', frm='xlsx', to='json', h1='Excel to JSON Converter', handler='xlsx2json', multi=True, accept='.xlsx,.xls,.xlsm,.ods', fromLabel='Excel', cta='Convert to JSON',
    kw='xlsx to json spreadsheet to json api', opts=[CHK('all', 'Include every sheet (keyed by sheet name)', False)],
    why='Turn an Excel workbook into JSON your code can use. The first row becomes the keys, and each following row becomes an object.',
    uses=['Load spreadsheet data into web apps', 'Seed databases from Excel files', 'Create mock API responses'])
add(slug='json-to-excel', cat='data', frm='json', to='xlsx', h1='JSON to Excel Converter', handler='json2xlsx', mode='both', multi=True, accept='.json,.jsonl,.ndjson,.txt', fromLabel='JSON',
    cta='Convert to Excel', textLabel='Paste your JSON', placeholder='[{"name":"Ada","age":36}]', sample='[{"name":"Ada","age":36,"city":"London"},{"name":"Alan","age":41,"city":"Cambridge"}]',
    kw='json to xlsx excel convert api data spreadsheet',
    why='Turn JSON into a real Excel workbook. Arrays of objects become rows; an object of arrays becomes several sheets. Nested fields are flattened into columns.',
    uses=['Give stakeholders API data in Excel form', 'Build quick reports from JSON exports', 'Share data with non-technical teammates'])
add(slug='xls-to-xlsx', cat='data', frm='xls', to='xlsx', h1='XLS to XLSX Converter', handler='xls2xlsx', multi=True, accept='.xls,.ods,.xlsm', fromLabel='XLS', cta='Convert to XLSX',
    kw='convert old excel xls to xlsx modern format', new=True,
    why='Legacy .xls files are rejected by many modern systems. Convert them into the current .xlsx workbook format with sheets and values preserved.',
    uses=['Upload old spreadsheets to modern portals', 'Open legacy files in current tools', 'Reduce file size'])
add(slug='json-to-yaml', cat='data', frm='json', to='yaml', h1='JSON to YAML Converter', handler='json2yaml', mode='both', multi=True, accept='.json,.txt', fromLabel='JSON', cta='Convert to YAML',
    textLabel='Paste your JSON', placeholder='{"name":"app","ports":[80,443]}', sample='{"version":"3.9","services":{"web":{"image":"nginx","ports":["80:80"]}}}',
    kw='json to yml convert kubernetes docker compose config',
    why='Config files for Kubernetes, Docker Compose and CI pipelines are usually YAML. Paste JSON and get clean, correctly indented YAML.',
    uses=['Convert API specs and configs to YAML', 'Make configs easier to read and comment', 'Migrate between tools quickly'])
add(slug='yaml-to-json', cat='data', frm='yaml', to='json', h1='YAML to JSON Converter', handler='yaml2json', mode='both', multi=True, accept='.yaml,.yml,.txt', fromLabel='YAML', cta='Convert to JSON',
    textLabel='Paste your YAML', placeholder='name: app\nports:\n  - 80\n  - 443', sample='name: app\nversion: 1.2.0\nports:\n  - 80\n  - 443\nenv:\n  DEBUG: false',
    opts=[SEL('indent', 'Indent', [['2', '2 spaces'], ['4', '4 spaces']], '2')], kw='yml to json convert validate yaml',
    why='Need JSON from a YAML config? Paste it and get valid JSON, with clear error messages if the YAML has a problem.',
    uses=['Feed YAML configs into JSON-only tools', 'Validate YAML syntax', 'Debug CI and Kubernetes manifests'])
add(slug='json-formatter', cat='data', frm='json', to='json', h1='JSON Formatter & Validator', handler='jsonfmt', mode='both', multi=True, accept='.json,.txt', fromLabel='JSON', cta='Format JSON',
    textLabel='Paste your JSON', placeholder='{"a":1,"b":[1,2,3]}', sample='{"name":"ConvertHive","tools":[{"id":1,"type":"image"},{"id":2,"type":"pdf"}],"private":true}',
    kw='json beautifier pretty print minify validate lint sort keys',
    opts=[SEL('indent', 'Format', [['2', '2 spaces'], ['4', '4 spaces'], ['tab', 'Tabs'], ['min', 'Minify']], '2'), CHK('sort', 'Sort keys alphabetically', False)],
    why='Make minified or messy JSON readable, or compress it for production. Errors are reported with the line and column, so you can fix them fast.',
    uses=['Pretty-print API responses', 'Find the exact spot of a JSON syntax error', 'Minify JSON before shipping'])
add(slug='xml-to-json', cat='data', frm='xml', to='json', h1='XML to JSON Converter', handler='xml2json', mode='both', multi=True, accept='.xml,.txt,.rss,.atom', fromLabel='XML', cta='Convert to JSON',
    textLabel='Paste your XML', placeholder='<note><to>Ada</to></note>', sample='<library name="City">\n  <book id="1"><title>Code</title><year>1999</year></book>\n  <book id="2"><title>Compilers</title><year>1986</year></book>\n</library>',
    opts=[CHK('infer', 'Convert numbers and booleans', True)], kw='xml to json convert feed sitemap rss soap',
    why='Make XML feeds, sitemaps and legacy API responses usable in modern code. Attributes are kept with an @ prefix and repeated elements become arrays.',
    uses=['Work with RSS, Atom and sitemap data', 'Modernise legacy XML APIs', 'Explore XML structure as JSON'])
add(slug='json-to-xml', cat='data', frm='json', to='xml', h1='JSON to XML Converter', handler='json2xml', mode='both', multi=True, accept='.json,.txt', fromLabel='JSON', cta='Convert to XML',
    textLabel='Paste your JSON', placeholder='{"note":{"to":"Ada"}}', sample='{"library":{"@name":"City","book":[{"@id":1,"title":"Code"},{"@id":2,"title":"Compilers"}]}}',
    opts=[TXT('root', 'Root element name', 'root', 'root', 'Used when the JSON has more than one top-level key.')], kw='json to xml convert api soap',
    why='Legacy systems and SOAP services still expect XML. Convert JSON into well-formed, indented XML. Keys that start with @ become attributes.',
    uses=['Send data to XML-only systems', 'Generate XML fixtures from JSON', 'Bridge old and new APIs'])
add(slug='csv-to-html', cat='data', frm='csv', to='html', h1='CSV to HTML Table Converter', handler='csv2html', mode='both', multi=True, accept='.csv,.tsv,.txt', fromLabel='CSV', cta='Convert to HTML table',
    textLabel='Paste CSV data', placeholder='name,age\nAda,36', sample='name,role\nAda,Engineer\nGrace,Admiral', opts=[DELIM, CHK('fragment', 'Table only (no page wrapper)', False)],
    kw='csv to html table generator embed website', new=True,
    why='Put spreadsheet data on a web page without writing markup. Paste CSV and get an accessible HTML table with a header row.',
    uses=['Embed price lists and schedules on a website', 'Create tables for emails and docs', 'Preview CSV as a table'])

# ================= AUDIO & VIDEO =================
for f in ['wav', 'm4a', 'ogg', 'flac']:
    add(slug=f'{f}-to-mp3', cat='audio', frm=f, to='mp3', h1=f'{fl(f)} to MP3 Converter', handler='audio2mp3', accept={'wav': '.wav', 'm4a': '.m4a,.aac,.mp4', 'ogg': '.ogg,.oga,.opus', 'flac': '.flac'}[f],
        fromLabel=fl(f), cta='Convert to MP3', showDelta=True, kw=f'convert {f} to mp3 audio online free no upload',
        opts=[SEL('kbps', 'Quality', [['128', '128 kbps: speech / small'], ['192', '192 kbps: good'], ['256', '256 kbps: great'], ['320', '320 kbps: best']], '192'), CHK('mono', 'Mono (halves the size)', False)],
        faq=([('How do I convert iPhone Voice Memos to MP3?', 'Share the voice memo to Files or save it, drop the .m4a file here and press Convert. The MP3 works on any device.')] if f == 'm4a' else []))
add(slug='mp3-to-wav', cat='audio', frm='mp3', to='wav', h1='MP3 to WAV Converter', handler='audio2wav', accept='.mp3,.m4a,.ogg,.flac,.aac,.wav', fromLabel='MP3', cta='Convert to WAV', showDelta=True,
    kw='convert mp3 to wav lossless audio editing sampling',
    why='Some editors, samplers and broadcast tools want uncompressed audio. Convert MP3 to 16-bit WAV with the original sample rate preserved.',
    uses=['Import audio into DAWs and samplers', 'Meet broadcast or upload requirements', 'Avoid further compression artefacts when editing'])
for f in ['mp4', 'mov', 'webm']:
    add(slug=f'{f}-to-mp3', cat='audio', frm=f, to='mp3', h1=f'{fl(f)} to MP3 Converter', handler='audio2mp3', accept={'mp4': '.mp4,.m4v', 'mov': '.mov', 'webm': '.webm'}[f],
        fromLabel=fl(f), cta='Extract MP3', showDelta=True, new=True, kw=f'extract audio from {f} video convert to mp3 online',
        opts=[SEL('kbps', 'Quality', [['128', '128 kbps: speech / small'], ['192', '192 kbps: good'], ['256', '256 kbps: great'], ['320', '320 kbps: best']], '192'), CHK('mono', 'Mono (halves the size)', False)],
        faq=[('How do I extract audio from a video?', 'Drop your video file and press Extract MP3. The audio track is decoded and encoded to MP3 on your device; the video is never uploaded. Very long videos need more memory, so a laptop is best.')])
add(slug='video-to-mp3', cat='audio', frm='mp4', to='mp3', h1='Video to MP3 Converter', handler='audio2mp3', accept='.mp4,.mov,.webm,.m4v,.mkv,.avi,.mp3,.m4a,.wav,.ogg', fromLabel='video', cta='Extract MP3', showDelta=True, new=True,
    kw='extract audio from video any format mp4 mov webm mp3 converter',
    opts=[SEL('kbps', 'Quality', [['128', '128 kbps: speech / small'], ['192', '192 kbps: good'], ['256', '256 kbps: great'], ['320', '320 kbps: best']], '192'), CHK('mono', 'Mono (halves the size)', False)],
    why='One drop zone for any video or audio your browser can play. Pull the soundtrack out as MP3 without installing an app.',
    uses=['Save lectures, interviews and podcasts as audio', 'Extract music from your own videos', 'Create small files for listening on the go'],
    faq=[('Which video formats are supported?', 'Whatever your browser can decode: MP4, MOV, WebM and M4V work in Chrome, Edge, Safari and Firefox. MKV and AVI depend on the codecs your browser includes, and may not work.')])

# ================= UTILITIES =================
add(slug='zip-files', cat='util', frm='zip', to='zip', h1='Create ZIP File Online', handler='zip', combine=True, accept='', fromLabel='any', cta='Create ZIP', showDelta=True, new=True,
    kw='compress files into zip archive online make zip folder', opts=[SEL('level', 'Compression', [['1', 'Fast'], ['6', 'Balanced'], ['9', 'Maximum']], '6')],
    why='Bundle several files into a single ZIP to email or upload. Nothing is sent anywhere, and the archive is created on your device.',
    uses=['Attach many files as one', 'Reduce size of text-heavy files', 'Package downloads quickly'])
add(slug='unzip-files', cat='util', frm='zip', to='zip', h1='Unzip Files Online', handler='unzip', multi=False, accept='.zip', fromLabel='ZIP', cta='Extract files', new=True,
    kw='extract zip online open zip file without software unzip',
    why='No zip tool on your computer or phone? Open a ZIP right in your browser, preview the files and download them individually or together.',
    uses=['Open ZIPs on locked-down work computers', 'Extract files on phones and tablets', 'Grab one file from a big archive'],
    faq=[('Can it open password-protected ZIPs?', 'No. Encrypted archives are not supported. Use a desktop app such as 7-Zip for those.')])
add(slug='qr-code-generator', cat='util', frm='qr', to='png', h1='QR Code Generator', handler='qr', mode='live', multi=False, fromLabel='text', cta='Generate QR code',
    textLabel='Link or text', placeholder='https://example.com', sample='https://example.com', new=True, kw='create qr code free link wifi text download png svg no expiry no signup',
    opts=[SEL('fmt', 'Format', [['png', 'PNG'], ['svg', 'SVG (vector, for print)']], 'png'), SEL('size', 'Size', [['256', '256 px'], ['512', '512 px'], ['1024', '1024 px'], ['2048', '2048 px']], '512', showIf=['fmt', 'png']),
          SEL('ec', 'Error correction', [['L', 'Low (smallest)'], ['M', 'Medium'], ['Q', 'Quartile'], ['H', 'High (survives damage)']], 'M'), dict(id='fg', label='Foreground', type='color', default='#000000'), dict(id='bg', label='Background', type='color', default='#ffffff')],
    why='Make a QR code for a link, text or Wi-Fi in a second. These codes are static, so they never expire and there is nothing to subscribe to, and nothing about them is sent to a server.',
    uses=['Link posters, menus and flyers to a website', 'Share Wi-Fi details or contact info', 'Print crisp vector QR codes as SVG'],
    faq=[('Do these QR codes expire?', 'No. The code simply encodes your text or link directly, with no tracking redirect, so it works forever. Unlike “dynamic” QR services, there is nothing to cancel or pay for.'),
         ('How do I make a Wi-Fi QR code?', 'Enter WIFI:T:WPA;S:YourNetworkName;P:YourPassword;; in the box above. Most phone cameras will offer to join the network when scanned.')])
add(slug='base64-encode-decode', cat='util', frm='base64', to='txt', h1='Base64 Encode & Decode', handler='b64', mode='text', multi=False, fromLabel='text', cta='Convert',
    textLabel='Text or Base64', placeholder='Type text to encode, or paste Base64 to decode…', sample='Hello, ConvertHive! ✓',
    opts=[SEL('dir', 'Direction', [['encode', 'Encode text → Base64'], ['decode', 'Decode Base64 → text']], 'encode'), CHK('urlsafe', 'URL-safe Base64', False, 'Uses - and _ instead of + and /, with no padding.')],
    kw='base64 encoder decoder online utf-8 string', new=True,
    why='Encode text to Base64 or decode a Base64 string back to readable text, with full Unicode (UTF-8) support and a URL-safe option.',
    uses=['Decode tokens, headers and API payloads', 'Encode credentials and configs for transport', 'Debug Base64 strings quickly'])

# ================= APPLICATION PHOTOS & DOCUMENTS (focused section) =================
CATS = {'apply': dict(slug='application-tools', name='Application Photos & Docs', title='Photo, Signature & PDF Size Tools for Applications', icon='apply',
        blurb='Make photos, signatures and PDFs meet online application rules: exact KB size, exact mm or pixel dimensions, signature cleanup and PDF size limits, with checks against the official requirements.',
        pain='Rejected uploads waste days. Resize, crop and compress to the exact size an application asks for, and see a pass/fail check for each rule.'), **CATS}

add(slug='compress-image-to-exact-kb', cat='apply', frm='jpg', to='jpg', h1='Compress Image to Exact KB Size', handler='imgtarget', accept='.jpg,.jpeg,.png,.webp,.heic,.heif,.avif,.bmp,.gif',
    fromLabel='image', cta='Compress to this size', showDelta=True, new=True, paste=True,
    kw='reduce image size to exact kb compress photo to 20kb 30kb 40kb 50kb 100kb 200kb passport signature form upload minimum size',
    opts=[NUM('targetKB', 'Maximum size (KB)', '50', 'e.g. 50', 'The file will be as large as possible without going over this.', min=1),
          NUM('minKB', 'Minimum size (KB), optional', '', 'e.g. 20', 'For forms that say “between 20 and 50 KB”. A file that is too small is padded invisibly.', min=0),
          SEL('dpi', 'Resolution (DPI)', [['0', 'Leave as is'], ['72', '72'], ['96', '96'], ['150', '150'], ['200', '200'], ['300', '300']], '0', 'Some forms check the DPI stored in the file.'), MAXW],
    why='Online forms reject photos and signatures that are even 1 KB over the limit, or below the minimum. Type your limit (for example 50 KB, or between 20 and 50 KB) and get a JPG that fits, at the best quality possible.',
    uses=['Upload photos and signatures to exam, visa and job forms', 'Hit a maximum and a minimum KB at the same time', 'Set the DPI stored in the file when a form asks for it'],
    steps=[('Add your image', 'Drop a JPG, PNG, WebP or HEIC image, or paste it from the clipboard.'), ('Enter the size limits', 'Type the maximum KB, and the minimum KB if the form has one.'),
           ('Compress', 'Press “Compress to this size”. The tool searches for the highest quality that fits.'), ('Download', 'Check the size shown, then download your JPG.')],
    faq=[('How do I compress an image to exactly 50 KB?', 'Enter 50 in “Maximum size (KB)” and press Compress. The tool finds the best quality that stays at or under 50 KB. Add a minimum (for example 40) if the form also has a lower limit.'),
         ('What if the form says the file must be between 20 KB and 50 KB?', 'Fill in both boxes. If your image compresses to less than the minimum, harmless invisible padding is added to the JPEG file, so it reaches the minimum without changing how the picture looks.'),
         ('Is KB 1,000 or 1,024 bytes?', 'We use 1 KB = 1,024 bytes, the way most operating systems and forms measure file size.')])
add(slug='resize-crop-photo', cat='apply', frm='jpg', to='jpg', h1='Resize Photo to Exact Size (mm, cm, px)', handler='studio', mode='file', multi=False, accept='', fromLabel='photo', cta='Create photo file',
    new=True, kw='resize photo to 35x45 mm 3.5x4.5 cm 2x2 inch passport size photo maker crop exact pixels kb dpi online',
    studio=dict(kind='photo', editable=True, label='Your photo', w=35, h=45, unit='mm', dpi=300, formats=['jpeg', 'png'], fileName='photo', specLine='Pick a preset or type your own size', head=None, rules={}, manual=[]),
    why='Applications ask for sizes like 35 × 45 mm, 3.5 × 4.5 cm, 2 × 2 inches or 600 × 600 pixels. Crop and resize your photo to the exact size in millimetres, centimetres, inches or pixels, and set the DPI and a KB limit at the same time.',
    uses=['Passport, visa, ID and exam photos in any unit', 'Crop with drag and zoom, and see the final frame live', 'Set the DPI, maximum KB and minimum KB in one step'],
    steps=[('Choose a size', 'Pick a preset (such as 35 × 45 mm) or type your own width, height and unit.'), ('Add your photo', 'Drop or choose a photo. HEIC iPhone photos work too.'),
           ('Position it', 'Drag to move, scroll or pinch to zoom, and rotate if needed.'), ('Create and download', 'Press “Create photo file”, check the size, then download.')],
    faq=[('How do I resize a photo to 35 x 45 mm?', 'Choose the “Passport 35 × 45 mm” preset (413 × 531 px at 300 DPI), add your photo, position your face in the frame and press Create. The file is saved at exactly that size.'),
         ('How are millimetres converted to pixels?', 'Pixels = millimetres ÷ 25.4 × DPI. At 300 DPI, 35 × 45 mm is 413 × 531 pixels. The tool shows the pixel size it will output.'),
         ('Does it check passport rules like head size?', 'It shows a head-size guide where the official rules give one. Judging the background, expression and lighting is up to you, which is why each requirement page lists them as a checklist.')])
add(slug='clean-and-resize-signature', cat='apply', frm='png', to='jpg', h1='Signature Cleaner & Resizer', handler='studio', mode='file', multi=False, accept='', fromLabel='signature', cta='Create signature file',
    new=True, kw='signature resize online remove background signature photo to jpg 140x60 6x2 cm 20kb transparent png clean scan',
    studio=dict(kind='signature', editable=True, label='Your signature', w=300, h=100, unit='px', dpi=200, formats=['jpeg', 'png'], fileName='signature', specLine='Photo or scan in, clean signature out', rules={}, manual=[]),
    why='A phone photo of a signature has shadows, a grey page and the wrong size. Clean the background, tighten the crop and resize it to the exact pixels or centimetres a form asks for, with a KB limit. You can also export a transparent PNG.',
    uses=['Exam and job application signature uploads', 'Make a transparent PNG signature for documents', 'Stack 3 copies for forms that ask for three signatures'],
    steps=[('Sign on white paper', 'Use a dark pen on plain white paper and take a clear, straight photo in good light.'), ('Add the photo', 'Drop or choose the picture of your signature.'),
           ('Tune it', 'Adjust Sensitivity and Boldness until the strokes look right. Pick a size preset or type your own.'), ('Create and download', 'Press “Create signature file” and download the result.')],
    faq=[('How do I resize a signature to 140 x 60 pixels?', 'Choose the “IBPS signature 140 × 60 px” preset (or type 140 × 60), add your signature photo, and press Create. A KB limit can be set in the Size & limits panel.'),
         ('How do I make a signature background transparent?', 'Tick “Transparent background (PNG)”. The paper is removed and only the ink remains, so you can place it on any document.'),
         ('Is my signature uploaded anywhere?', 'No. The image is processed in your browser and never sent to a server, which matters for something as personal as a signature.')])
add(slug='compress-pdf-to-size', cat='apply', frm='pdf', to='pdf', h1='Compress PDF to a Specific Size (KB or MB)', handler='pdfsize', multi=False, accept='.pdf', fromLabel='PDF', cta='Compress to this size', showDelta=True, new=True,
    kw='compress pdf to 100kb 200kb 300kb 500kb 1mb 2mb reduce pdf size to exact limit form upload certificate marksheet',
    opts=[NUM('size', 'Maximum size', '300', 'e.g. 300', min=1), SEL('unit', 'Unit', [['KB', 'KB'], ['MB', 'MB']], 'KB')],
    why='Application portals often cap certificates and marksheets at 100 KB, 300 KB or 1 MB. Enter your limit and the PDF is compressed in stronger and stronger steps until it fits, without uploading it anywhere.',
    uses=['Certificates and marksheets for exam and job forms', 'Visa and university application documents', 'Anything with a hard KB or MB limit'],
    steps=[('Add your PDF', 'Drop the PDF you need to shrink.'), ('Enter the limit', 'Type the maximum size and choose KB or MB.'), ('Compress', 'Press “Compress to this size”. The tool tries stronger settings until it fits.'),
           ('Check and download', 'The result size is shown, and the original is kept if it is already under the limit.')],
    faq=[('How do I compress a PDF to 300 KB?', 'Enter 300, keep the unit on KB and press Compress. The tool compresses the images inside the PDF in steps until it is under 300 KB, keeping text sharp, or tells you the smallest size it could reach without hurting readability.'),
         ('Why can’t I select text after compressing?', 'To reach small sizes, pages are turned into compressed images. Keep your original if you need searchable text.'),
         ('What if my PDF cannot reach the limit?', 'Very long documents may stay larger than the limit. Split the PDF, remove unneeded pages, or scan at a lower resolution.')])
