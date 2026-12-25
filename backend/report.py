"""Build a download in memory without writing to the workspace."""
from io import BytesIO
import os
from pathlib import Path
import re
import textwrap

from docx import Document
from fastapi import HTTPException, Response
from PIL import Image, ImageDraw, ImageFont
from pydantic import BaseModel, Field


class Report(BaseModel):
    text: str = Field(min_length=1,max_length=24000)


def export(kind, report):
    text = re.sub(r"[\x00-\x08\x0b-\x1f\ufffe\uffff]","",report.text.replace("\r",""))
    buf = BytesIO()
    if kind == "docx":
        document = Document()
        document.add_heading("LocAI · Araştırma",0)
        for line in text.splitlines():
            if line.strip():
                document.add_paragraph(line)
        document.save(buf)
        mime = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    else:
        try:
            font = ImageFont.truetype(str(Path(os.environ["SystemRoot"])/"Fonts"/"arial.ttf"),22)
        except OSError:
            raise HTTPException(503,"PDF için Windows Arial yazı tipi bulunamadı.")
        pages = []
        y = 1600
        for paragraph in text.splitlines():
            for line in textwrap.wrap(paragraph,88) or [""]:
                while True:
                    if y > 1510:
                        if len(pages)>=12:
                            raise HTTPException(413,"PDF 12 sayfayı aşıyor. Word biçimini seç.")
                        page=Image.new("RGB",(1160,1640),"white")
                        pages.append(page)
                        draw=ImageDraw.Draw(page)
                        draw.text((80,54),f"LocAI   /   Araştırma                                      {len(pages):02}",font=font,fill="#137664")
                        draw.line((80,98,1080,98),fill="#bed9d3",width=2)
                        y=126
                    end=len(line)
                    while end>1 and font.getlength(line[:end])>990:
                        end-=1
                    draw.text((80,y),line[:end],font=font,fill="#172435")
                    y+=33
                    line=line[end:]
                    if not line:
                        break
        if not pages:
            raise HTTPException(422,"Rapor boş.")
        pages[0].save(buf,"PDF",save_all=True,append_images=pages[1:],resolution=140,quality=93)
        mime="application/pdf"
    return Response(buf.getvalue(),media_type=mime,headers={
        "Content-Disposition":f'attachment; filename="LocAI-rapor.{kind}"'})

