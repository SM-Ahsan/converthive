# -*- coding: utf-8 -*-
GUIDES = [
 dict(slug='how-to-convert-heic-to-jpg',
  title='How to Convert HEIC to JPG on Windows, Mac, iPhone & Android',
  h1='How to convert HEIC to JPG (Windows, Mac, iPhone & Android)',
  desc='Four easy ways to turn iPhone HEIC photos into JPG, plus how to stop your iPhone saving HEIC in the first place.',
  answer='<strong>The fastest way to convert HEIC to JPG:</strong> drop the photos into a browser-based converter, press Convert and download standard JPGs. No app, no upload and no account needed.',
  tools=['heic-to-jpg', 'heic-to-png', 'image-to-pdf', 'compress-image'],
  body='''<p>HEIC (High Efficiency Image Format) is what iPhones use by default. It saves roughly half the space of JPG at similar quality, but many Windows apps, websites, job portals and Android phones cannot open it. Here is how to get a normal JPG.</p>
<h2>Method 1: Convert in your browser (any device)</h2>
<ol class="steps"><li><div><b>Open the HEIC to JPG tool</b>Use the converter linked below on any computer, iPhone or Android phone.</div></li><li><div><b>Add your photos</b>You can select many at once. They stay on your device.</div></li><li><div><b>Convert and download</b>Download each JPG, or all of them as one ZIP.</div></li></ol>
<h2>Method 2: Make your iPhone send JPG automatically</h2>
<p>Go to <strong>Settings → Photos</strong> and under <em>Transfer to Mac or PC</em> choose <strong>Automatic</strong>. iOS then converts photos to JPG when you plug in or AirDrop them to other devices.</p>
<h2>Method 3: Stop shooting HEIC</h2>
<p>Go to <strong>Settings → Camera → Formats</strong> and choose <strong>Most Compatible</strong>. New photos are saved as JPG. The trade-off: files are about twice as large.</p>
<h2>Method 4: Open HEIC natively on Windows</h2>
<p>Windows 10 and 11 can open HEIC after installing the HEIF Image Extensions from the Microsoft Store (some setups also need the HEVC extension). This lets you view the photo but does not make it work on websites, so converting is still the more reliable fix.</p>
<h2>Will converting reduce quality?</h2>
<p>A little, because JPG is lossy, but at 90% quality the difference is hard to see. Keep your original HEIC files if you may edit them later.</p>''',
  faq=[('Why are my iPhone photos HEIC?', 'iOS uses HEIC by default because it stores the same quality in about half the space of JPG.'),
       ('Does converting HEIC to JPG remove location data?', 'Converting in this tool redraws the image, which drops the hidden metadata. For a guaranteed clean copy use the Remove EXIF tool.')]),
 dict(slug='how-to-compress-pdf-for-email',
  title='How to Compress a PDF for Email (Under 1MB, 2MB or 25MB)',
  h1='How to compress a PDF so it can be emailed',
  desc='Why PDFs are so big, what email limits really are, and how to shrink a PDF to 1MB, 2MB or under 25MB without installing software.',
  answer='<strong>To make a PDF smaller:</strong> choose a compression level (or a target such as 1 MB or 2 MB), compress it in your browser and download the smaller file. Scans and photo-heavy PDFs shrink the most, often by 70–90%.',
  tools=['compress-pdf', 'compress-pdf-to-1mb', 'compress-pdf-to-2mb', 'split-pdf', 'delete-pdf-pages'],
  body='''<h2>What size limit do you actually need?</h2>
<ul><li><strong>Gmail:</strong> attachments up to 25 MB in total.</li><li><strong>Many job and government portals:</strong> often 1–5 MB per file. Always check the form’s instructions.</li><li><strong>Chat apps and some corporate mail servers:</strong> frequently lower than Gmail.</li></ul>
<h2>Why is my PDF so big?</h2>
<p>Almost always because of images. A scanned page at 300 DPI can be several megabytes by itself, while a text-only PDF page is a few kilobytes. If your PDF is a scan or full of photos, compression helps a lot. If it is mostly text, there is little to gain.</p>
<h2>Step by step</h2>
<ol class="steps"><li><div><b>Pick the right tool</b>Use “Compress PDF” for a general reduction, or “Compress PDF to 1MB / 2MB” when you have a hard limit.</div></li><li><div><b>Choose a level</b>The default “High quality” level keeps text and graphics exactly as they are and only re-compresses the photos and scans inside. “Smallest file” compresses the images harder but text always stays sharp.</div></li><li><div><b>Check the result</b>Zoom in on the output. If it is not small enough, try “Balanced”, or split the PDF into two parts instead of lowering quality.</div></li></ol>
<h2>Other ways to shrink a PDF</h2>
<ul><li>Delete pages you do not need</li><li>Re-scan at 150 DPI instead of 300</li><li>Split a large PDF and send in two emails</li></ul>
<p>One honest caveat: the strongest settings compress the photos inside harder, so images can look a little softer. Text stays sharp and searchable. Keep the original file as a backup.</p>''',
  faq=[('Is it safe to compress confidential PDFs here?', 'Yes. The file is processed in your browser and never uploaded.'),
       ('Why did my PDF get bigger?', 'Text-based PDFs are already compact and there is little to optimise. The tool keeps your original if the result would not be smaller.')]),
 dict(slug='webp-vs-jpg-vs-png',
  title='WebP vs JPG vs PNG: Which Image Format Should You Use?',
  h1='WebP vs JPG vs PNG: which image format should you use?',
  desc='A plain-English comparison of WebP, JPG and PNG: file size, quality, transparency, compatibility and when to use each.',
  answer='<strong>Short answer:</strong> use JPG for photos that must work everywhere, PNG for screenshots, logos and anything transparent, and WebP for websites where smaller files and faster pages matter.',
  tools=['webp-to-jpg', 'webp-to-png', 'png-to-webp', 'jpg-to-webp', 'png-to-jpg', 'compress-image'],
  body='''<table class="cmp"><thead><tr><th>Feature</th><th>JPG</th><th>PNG</th><th>WebP</th></tr></thead><tbody>
<tr><td><strong>Compression</strong></td><td>Lossy</td><td>Lossless</td><td>Lossy or lossless</td></tr>
<tr><td><strong>Best for</strong></td><td>Photos</td><td>Screenshots, logos, graphics</td><td>Web images</td></tr>
<tr><td><strong>Transparency</strong></td><td>No</td><td>Yes</td><td>Yes</td></tr>
<tr><td><strong>File size</strong></td><td>Small</td><td>Large for photos</td><td>Usually smallest</td></tr>
<tr><td><strong>Compatibility</strong></td><td>Universal</td><td>Universal</td><td>All modern browsers; some older apps and upload forms reject it</td></tr></tbody></table>
<h2>Use JPG when…</h2><p>You are sharing photos by email or chat, uploading to forms, or sending to print. It is accepted everywhere.</p>
<h2>Use PNG when…</h2><p>You need a transparent background, crisp text and lines (screenshots), or a lossless master copy for editing.</p>
<h2>Use WebP when…</h2><p>You publish images on a website. WebP is typically around a quarter to a third smaller than JPG at similar visual quality, which makes pages load faster and can help Core Web Vitals.</p>
<h2>The common problem</h2><p>You save an image from a website and get a .webp file that your editor or upload form rejects. Convert it to JPG (or PNG if it needs transparency) in seconds with the converters below.</p>''',
  faq=[('Is WebP better than JPG?', 'For websites, usually yes, because files are smaller at similar quality. For maximum compatibility outside browsers, JPG is still safer.'),
       ('Does converting WebP to JPG lose quality?', 'A small amount, since both are lossy. Use a high quality setting (90%+) to keep it minimal.')]),
 dict(slug='how-to-reduce-image-size-without-losing-quality',
  title='How to Reduce Image Size (KB or MB) Without Losing Quality',
  h1='How to reduce image size without losing quality',
  desc='Practical steps to shrink photos to 100KB, 200KB or 500KB for forms, email and websites, with the quality settings that work.',
  answer='<strong>To reduce image size:</strong> use JPG or WebP at 75–85% quality, resize to the dimensions you actually need, and, if a form demands an exact limit, use a target-size compressor such as “compress to 100KB”.',
  tools=['compress-image-to-100kb', 'compress-image-to-200kb', 'compress-image-to-500kb', 'compress-image', 'resize-image'],
  body='''<h2>The three levers</h2>
<ol class="steps"><li><div><b>Format</b>Photos are smallest as JPG or WebP. PNG is best for graphics but huge for photos.</div></li><li><div><b>Quality</b>75–85% is the sweet spot. Below 60% artefacts appear; above 90% the file grows for no visible gain.</div></li><li><div><b>Dimensions</b>A 4000-pixel photo is overkill for a web page or form. Halving width and height cuts the pixel count to a quarter.</div></li></ol>
<h2>When a form says “under 100 KB”</h2>
<p>Use a target-size compressor. It tries different quality levels until the file lands just under your limit, and only shrinks dimensions if it has to. Passport-style photos and signatures generally stay clear at 50–100 KB.</p>
<h2>Quick reference</h2>
<table class="cmp"><thead><tr><th>Use</th><th>Typical size</th><th>Tip</th></tr></thead><tbody>
<tr><td>Form uploads</td><td>50–200 KB</td><td>Use target-size compression</td></tr>
<tr><td>Email photos</td><td>200–500 KB</td><td>Resize to ~1600 px wide</td></tr>
<tr><td>Website images</td><td>50–150 KB</td><td>WebP at 80%, sized to display width</td></tr></tbody></table>
<h2>Keep a copy of the original</h2><p>Compression is lossy. Always keep the full-size original for editing or printing.</p>''',
  faq=[('How do I reduce a photo to 100KB?', 'Use the Compress Image to 100KB tool. It finds the highest quality that fits.'),
       ('Is it free and private?', 'Yes. Compression happens in your browser and the image is never uploaded.')]),
 dict(slug='fix-csv-garbled-characters-in-excel',
  title='How to Fix Garbled Characters When Opening a CSV in Excel',
  h1='How to fix strange characters (like é or ’) when opening CSV in Excel',
  desc='Why Excel garbles accents and symbols in UTF-8 CSV files, and three ways to fix it, including adding a BOM automatically.',
  answer='<strong>The fix:</strong> Excel often misreads UTF-8 CSV files as an older encoding. Save the CSV as UTF-8 with a byte-order mark (BOM) or import it using Data → From Text/CSV and choose UTF-8.',
  tools=['json-to-csv', 'excel-to-csv', 'csv-to-excel', 'csv-to-json'],
  body='''<h2>Why it happens</h2>
<p>CSV has no way to declare its encoding. When you double-click a UTF-8 CSV, Excel often assumes a legacy Windows encoding, so “é” becomes “Ã©” and a curly apostrophe turns into “â€™”. The data is fine. Excel is just guessing wrong.</p>
<h2>Fix 1: Import with the right encoding</h2>
<p>In Excel choose <strong>Data → From Text/CSV</strong>, select the file, and set <em>File Origin</em> to <strong>65001: Unicode (UTF-8)</strong>, then Load.</p>
<h2>Fix 2: Add a BOM (byte-order mark)</h2>
<p>A BOM is a tiny marker at the start of the file that tells Excel it is UTF-8. Our JSON to CSV and Excel to CSV tools add it by default with the “Excel-safe UTF-8” option.</p>
<h2>Fix 3: Skip CSV, use XLSX</h2>
<p>An .xlsx file stores its encoding and column types, so there is nothing to guess. Convert the CSV to Excel format and open that instead.</p>
<h2>Other common CSV annoyances</h2>
<ul><li><strong>Everything in one column:</strong> the delimiter is a semicolon but Excel expects a comma (common in Europe). Choose the delimiter explicitly.</li><li><strong>Leading zeros vanish:</strong> ZIP codes and IDs get treated as numbers. Import columns as Text, or keep the data as XLSX with text cells.</li></ul>''',
  faq=[('What is a BOM in a CSV file?', 'A byte-order mark is a short invisible sequence at the start of a text file. For UTF-8 it signals the encoding, which Excel uses to display special characters correctly.'),
       ('Does Google Sheets have this problem?', 'Usually not. Google Sheets detects UTF-8 CSV files correctly.')]),
]
