from fpdf import FPDF

# Create instance of FPDF class
pdf = FPDF()

# Add a page
pdf.add_page()

# Set font
pdf.set_font("Arial", size=12)

# Add text to PDF
text = """This is a test document for PDF summarization. It contains some sample text that we will use to test the API functionality.

The PDF Summarization API is designed to extract text from PDF documents and generate concise summaries. This test document will help us verify that the API is working correctly.

The API processes PDF files by:
1. Extracting text content from each page
2. Analyzing the content to identify key points
3. Generating a summary of the main ideas
4. Saving the summary in JSON format

This is additional text to make the document longer and more representative of a typical PDF document that might be processed by the API. The summary should capture the essential information while reducing the overall length of the content."""

# Add text to PDF
for line in text.split('\n'):
    pdf.cell(200, 10, txt=line, ln=True)

# Save the PDF
pdf.output("test_document.pdf")
print("Test PDF created successfully!")