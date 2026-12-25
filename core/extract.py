import io
import json
import sys
import zipfile


def extract(data, ext):
    if ext == ".pdf":
        import pypdfium2 as pdf
        with pdf.PdfDocument(data) as doc:
            if len(doc) > 500:
                raise ValueError()
            for page in doc:
                yield page.get_textpage().get_text_bounded()
                page.close()
    elif ext == ".docx":
        from docx import Document
        from docx.table import Table
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            if sum(i.file_size for i in z.infolist()) > 50000000:
                raise ValueError()
        parts = []
        for item in Document(io.BytesIO(data)).iter_inner_content():
            if isinstance(item, Table):
                parts.extend(" | ".join(c.text for c in row.cells) for row in item.rows)
            else:
                parts.append(item.text)
        yield "\n".join(parts)
    else:
        if data.startswith((b"\xff\xfe", b"\xfe\xff")):
            yield data.decode("utf-16")
        else:
            try:
                yield data.decode("utf-8-sig")
            except UnicodeError:
                yield data.decode("cp1254")


if __name__ == "__main__":
    pages = []
    total = 0
    for text in extract(sys.stdin.buffer.read(), sys.argv[1]):
        total += len(text)
        if total > 2000000 or "\x00" in text:
            raise ValueError()
        pages.append(text)
    sys.stdout.buffer.write(json.dumps(pages, ensure_ascii=False).encode())

