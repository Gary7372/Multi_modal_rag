import json
import os
import pandas as pd


def process_files_to_csv_with_page_numbers(json_file_path, source_folder, output_folder=None):
    """
    Reads JSON mapping, renames Excel files to Page numbers, and converts them to CSV.
    """
    # Default output to source folder if not specified
    if output_folder is None:
        output_folder = source_folder

    # 1. Load the mapping from the JSON file
    file_page_map = {}
    try:
        with open(json_file_path, 'r') as f:
            data = json.load(f)

        for element in data.get('elements', []):
            if 'filePaths' in element and 'Page' in element:
                # Extract filename from path (e.g., "tables/fileoutpart0.xlsx" -> "fileoutpart0.xlsx")
                full_path = element['filePaths'][0]
                original_filename = os.path.basename(full_path)
                page_num = element['Page']
                file_page_map[original_filename] = page_num

    except Exception as e:
        print(f"Error reading JSON: {e}")
        return

    # 2. Process files
    if not os.path.exists(source_folder):
        print(f"Error: Folder '{source_folder}' not found.")
        return

    print(f"Processing files in '{source_folder}'...\n")

    used_names = {}  # To handle multiple tables on the same page

    # Iterate through all files in the source folder
    files_processed = 0
    for filename in os.listdir(source_folder):
        # We only care about files that are in our JSON map
        if filename in file_page_map:
            page_num = file_page_map[filename]

            # Create new base name: "Page_3"
            new_base_name = f"Page_{page_num}"

            # Handle duplicates (e.g., Page_3.csv, Page_3_2.csv)
            if new_base_name in used_names:
                used_names[new_base_name] += 1
                final_name = f"{new_base_name}_{used_names[new_base_name]}.csv"
            else:
                used_names[new_base_name] = 1
                final_name = f"{new_base_name}.csv"

            # Construct full paths
            input_path = os.path.join(source_folder, filename)
            output_path = os.path.join(output_folder, final_name)

            try:
                # Read Excel and Write CSV
                df = pd.read_excel(input_path)
                df.to_csv(output_path, index=False, encoding='utf-8')
                print(f"Converted: {filename}  -->  {final_name}")
                files_processed += 1
            except Exception as e:
                print(f"Failed to convert {filename}: {e}")

    print(f"\nDone. Processed {files_processed} files.")


# --- Configuration ---
json_path = 'output/structuredData.json'
files_folder = 'output/tables'  # Folder containing the .xlsx files

if __name__ == "__main__":
    process_files_to_csv_with_page_numbers(json_path, files_folder)
