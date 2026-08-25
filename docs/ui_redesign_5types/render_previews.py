import pypdfium2 as pdfium
for n in ['01-01','02-02','03-03','04-04','05-05']:
    pdf = pdfium.PdfDocument(f'{n}.pdf')
    page = pdf[0]
    bmp = page.render(scale=1.4)
    img = bmp.to_pil()
    img.save(f'{n}_preview.png')
    print('preview', n)
