from pypdf import PdfReader

reader = PdfReader("/Users/zhuziheng/Downloads/学习/CS1101S/lecture-L2A.print.pdf")
print(reader.pages[4].extract_text())