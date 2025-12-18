from flask import Flask, render_template, request, redirect, url_for
import csv
import os
import base64

app = Flask(__name__)

PHOTO_FOLDER = "photos"
os.makedirs(PHOTO_FOLDER, exist_ok=True)

ALUMNI_FILE = "alumni_data.csv"
OUTPUT_FILE = "output.csv"

# Load existing alumni data
def load_alumni():
    alumni = {}
    if os.path.exists(ALUMNI_FILE):
        with open(ALUMNI_FILE, "r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                alumni[row["Phone Number"].strip()] = row
    return alumni

# Check if user already submitted attendance
def already_registered(phone):
    if os.path.exists(OUTPUT_FILE):
        with open(OUTPUT_FILE, "r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row["Phone Number"].strip() == phone:
                    return True
    return False

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        phone = request.form.get("phone").strip()
        alumni = load_alumni()
        if already_registered(phone):
            return render_template("message.html", message="Hey, you are already registered. Thank you!")
        if phone in alumni:
            return render_template("existing.html", user=alumni[phone])
        else:
            return render_template("new.html", phone=phone)
    return render_template("index.html")

@app.route("/submit", methods=["POST"])
def submit():
    phone = request.form.get("phone", "").strip()

    if not phone:
        return "Phone number missing. Please go back and try again."

    full_name = request.form.get("full_name", phone).strip()
    email = request.form.get("email", "").strip()
    family = request.form.get("family", "").strip()
    food = request.form.get("food", "").strip()
    user_type = request.form.get("user_type", "new")
    photo_data = request.form.get("photo_data", "")

    # Save photo
    photo_filename = ""
    if photo_data:
        header, encoded = photo_data.split(",", 1)
        image_bytes = base64.b64decode(encoded)
        safe_name = full_name.strip().replace(" ", "_")
        safe_phone = phone.strip()
        photo_filename = f"{safe_name}_{safe_phone}.jpg"
        with open(os.path.join(PHOTO_FOLDER, photo_filename), "wb") as f:
            f.write(image_bytes)

    # Save to output.csv
    file_exists = os.path.exists(OUTPUT_FILE)
    with open(OUTPUT_FILE, "a", newline="", encoding="utf-8") as f:
        fieldnames = ["Full Name","Phone Number","Email","Family Members","Food Preference","User Type","Photo Filename"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if not file_exists:
            writer.writeheader()
        writer.writerow({
            "Full Name": full_name,
            "Phone Number": phone,
            "Email": email,
            "Family Members": family,
            "Food Preference": food,
            "User Type": user_type,
            "Photo Filename": photo_filename
        })

    return render_template("message.html", message="Registration completed successfully!")


if __name__ == "__main__":
    app.run(
        host="localhost",
        port=5000,
        debug=True,
        ssl_context="adhoc"
    )
