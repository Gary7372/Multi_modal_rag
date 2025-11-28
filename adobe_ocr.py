import os
import json
import zipfile
from adobe.pdfservices.operation.auth.service_principal_credentials import ServicePrincipalCredentials
from adobe.pdfservices.operation.pdf_services import PDFServices
from adobe.pdfservices.operation.pdf_services_media_type import PDFServicesMediaType
from adobe.pdfservices.operation.pdfjobs.jobs.extract_pdf_job import ExtractPDFJob
from adobe.pdfservices.operation.pdfjobs.params.extract_pdf.extract_element_type import ExtractElementType
from adobe.pdfservices.operation.pdfjobs.params.extract_pdf.extract_pdf_params import ExtractPDFParams
from adobe.pdfservices.operation.pdfjobs.result.extract_pdf_result import ExtractPDFResult

# --- CONFIG ---
#CLIENT_ID = 'client_id'
#CLIENT_SECRET = 'client_secret'
INPUT_PDF = 'Data/qatar_test_doc.pdf'
OUTPUT_DIR = 'output'

os.makedirs(OUTPUT_DIR, exist_ok=True)


# --- FUNCTIONS ---
def initialize_pdf_services(client_id: str, client_secret: str) -> PDFServices:
    """Initialize Adobe PDF Services client."""
    credentials = ServicePrincipalCredentials(client_id=client_id, client_secret=client_secret)
    return PDFServices(credentials=credentials)


def read_pdf(file_path: str) -> bytes:
    """Read PDF file as bytes."""
    with open(file_path, 'rb') as f:
        return f.read()


def upload_pdf(pdf_services: PDFServices, pdf_bytes: bytes):
    """Upload PDF to Adobe PDF Services."""
    return pdf_services.upload(input_stream=pdf_bytes, mime_type=PDFServicesMediaType.PDF)


def configure_extraction():
    """Configure extraction parameters (tables only)."""
    return ExtractPDFParams(elements_to_extract=[ExtractElementType.TABLES])


def submit_extraction_job(pdf_services: PDFServices, input_asset, extract_params) -> ExtractPDFResult:
    """Submit extraction job and get result."""
    extract_job = ExtractPDFJob(input_asset=input_asset, extract_pdf_params=extract_params)
    location = pdf_services.submit(extract_job)
    return pdf_services.get_job_result(location, ExtractPDFResult)


def save_zip_result(pdf_services: PDFServices, result: ExtractPDFResult, output_dir: str) -> str:
    """Save extracted result as ZIP file."""
    result_asset = result.get_result().get_resource()
    stream_asset = pdf_services.get_content(result_asset)
    zip_path = os.path.join(output_dir, 'tables_result.zip')
    with open(zip_path, 'wb') as f:
        f.write(stream_asset.get_input_stream())
    return zip_path


def extract_zip(zip_path: str, output_dir: str):
    """Extract ZIP contents."""
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall(output_dir)


def read_structured_json(json_path: str):
    """Read structured JSON and extract tables."""
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    tables = [el for el in data.get('elements', []) if 'Table' in el.get('Path', '')]
    return tables


# --- MAIN SCRIPT ---
def main():
    pdf_services = initialize_pdf_services(CLIENT_ID, CLIENT_SECRET)
    pdf_bytes = read_pdf(INPUT_PDF)
    input_asset = upload_pdf(pdf_services, pdf_bytes)
    extract_params = configure_extraction()

    result = submit_extraction_job(pdf_services, input_asset, extract_params)
    zip_path = save_zip_result(pdf_services, result, OUTPUT_DIR)

    extract_zip(zip_path, OUTPUT_DIR)

    json_path = os.path.join(OUTPUT_DIR, 'structuredData.json')
    tables = read_structured_json(json_path)

    print(f"Extracted {len(tables)} tables from {INPUT_PDF}")


if __name__ == '__main__':
    main()
