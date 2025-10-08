# RAG-based PDF QA Agent

A Retrieval-Augmented Generation (RAG) agent that answers questions using content retrieved from PDF files.  
The assistant only uses the provided context (`page_contents` + `page_number`) and always points to the correct page for reference.

## Features
- Extracts and indexes PDF content for retrieval.
- Answers only from retrieved context (no hallucinations).
- Provides page references for navigation.

## Usage
1. Add your PDF file(s) to the `documents/` folder.
2. Run the pipeline to build the vector index.
3. Ask questions about the PDF
