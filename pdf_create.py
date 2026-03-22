from fpdf import FPDF

pdf = FPDF()
pdf.add_page()
pdf.set_font("Arial", size=12)
text = """Artificial Intelligence (AI) is a branch of computer science that aims to create machines 
that can perform tasks that normally require human intelligence. Some of the main areas of AI include 
machine learning, natural language processing, computer vision, robotics, and expert systems. AI is 
being applied in various industries such as healthcare, finance, education, and transportation to 
automate tasks, improve decision-making, and enhance productivity. The development of AI involves 
designing algorithms that can learn from data and make predictions or decisions. As AI technology 
advances, it raises ethical considerations about privacy, job displacement, and accountability."""
pdf.multi_cell(0, 10, text)
pdf.output("sample_ai.pdf")
print("PDF created: sample_ai.pdf")