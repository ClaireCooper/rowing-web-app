import os.path

from flask import Blueprint, flash, redirect, render_template, request, url_for
import pandas as pd
from werkzeug.utils import secure_filename

main = Blueprint("main", __name__)


# Configuration
UPLOAD_FOLDER = "uploads"
ALLOWED_EXTENSIONS = {"xlsx"}

# Create upload directory if it doesn't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@main.route("/", methods=["GET", "POST"])
def main_get_post():
    if request.method == "POST":
        try:
            # Get form data
            start_distance1 = float(request.form.get("startDistance1", 0))
            end_distance1 = float(request.form.get("endDistance1", 0))
            start_distance2 = float(request.form.get("startDistance2", 0))
            end_distance2 = float(request.form.get("endDistance2", 0))

            # Validate distances
            if start_distance1 >= end_distance1:
                flash("Dataset 1: End distance must be greater than start distance.", "error")
                return redirect(url_for(".main_get_post"))

            if start_distance2 >= end_distance2:
                flash("Dataset 2: End distance must be greater than start distance.", "error")
                return redirect(url_for(".main_get_post"))

            # Handle file uploads
            file1 = request.files.get("excelFile1")
            file2 = request.files.get("excelFile2")

            if not file1 or not file2:
                flash("Please upload both Excel files.", "error")
                return redirect(url_for(".main_get_post"))

            if not (allowed_file(file1.filename) and allowed_file(file2.filename)):
                flash("Please upload valid .xlsx files only.", "error")
                return redirect(url_for(".main_get_post"))

            # Save uploaded files
            filename1 = secure_filename(file1.filename)
            filename2 = secure_filename(file2.filename)

            filepath1 = os.path.join(UPLOAD_FOLDER, filename1)
            filepath2 = os.path.join(UPLOAD_FOLDER, filename2)

            file1.save(filepath1)
            file2.save(filepath2)

            # Process the Excel files (basic info)
            try:
                df1 = pd.read_excel(filepath1)
                df2 = pd.read_excel(filepath2)

                # Print processing results to console
                print("=" * 50)
                print("FORM SUBMISSION PROCESSED")
                print("=" * 50)
                print("Dataset 1:")
                print(f"  File: {filename1}")
                print(f"  Start Distance: {start_distance1}")
                print(f"  End Distance: {end_distance1}")
                print(f"  Distance Range: {end_distance1 - start_distance1}")
                print(f"  Excel Shape: {df1.shape}")
                print(f"  Excel Columns: {list(df1.columns)}")
                print()
                print("Dataset 2:")
                print(f"  File: {filename2}")
                print(f"  Start Distance: {start_distance2}")
                print(f"  End Distance: {end_distance2}")
                print(f"  Distance Range: {end_distance2 - start_distance2}")
                print(f"  Excel Shape: {df2.shape}")
                print(f"  Excel Columns: {list(df2.columns)}")
                print("=" * 50)

                # Create success message
                success_msg = f"""
                Form submitted successfully!<br>
                Dataset 1: {filename1} (Range: {start_distance1} to {end_distance1})
                Dataset 2: {filename2} (Range: {start_distance2} to {end_distance2})
                Check console for detailed processing information.
                """
                flash(success_msg, "success")

            except Exception as e:
                flash(f"Error processing Excel files: {str(e)}", "error")
        except ValueError:
            flash("Please enter valid numeric values for distances.", "error")
        except Exception as e:
            flash(f"An error occurred: {str(e)}", "error")

        return redirect(url_for(".main_get_post"))

    return render_template("form.html")
