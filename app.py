
import streamlit as st
import datetime
import hashlib
from reportlab.lib.pagesizes import landscape, A4
from reportlab.pdfgen import canvas
import os

# ---------------- BLOCKCHAIN ---------------- #
class Block:
    def __init__(self, index, timestamp, data, previous_hash):
        self.index = index
        self.timestamp = timestamp
        self.data = data
        self.previous_hash = previous_hash
        self.hash = self.hash_block()

    def hash_block(self):
        import hashlib
        sha = hashlib.sha256()
        sha.update(str(self.index).encode('utf-8') +
                   str(self.timestamp).encode('utf-8') +
                   str(self.data).encode('utf-8') +
                   str(self.previous_hash).encode('utf-8'))
        return sha.hexdigest()


class Blockchain:
    def __init__(self):
        self.chain = [self.create_genesis_block()]

    def create_genesis_block(self):
        return Block(0, str(datetime.datetime.now()), {"name": "Genesis", "uid": "0"}, "0")

    def add_block(self, data):
        prev_block = self.chain[-1]
        new_block = Block(len(self.chain), str(datetime.datetime.now()), data, prev_block.hash)
        self.chain.append(new_block)

    def verify_certificate(self, name, uid):
        for block in self.chain:
            if block.data.get("name") == name and block.data.get("uid") == uid:
                return True, block
        return False, None


# ---------------- CERTIFICATE ---------------- #
def generate_certificate(name, uid, event, logo_path="Screenshot 2025-06-30 132830.png"):
    file_name = f"certificate_{name}_{uid}.pdf"
    c = canvas.Canvas(file_name, pagesize=landscape(A4))

    width, height = landscape(A4)

    # Border
    c.setLineWidth(4)
    c.rect(30, 30, width - 60, height - 60)

    # Logo (top-center inside border)
    if os.path.exists(logo_path):
        logo_width = 120
        logo_height = 120
        c.drawImage(logo_path, (width - logo_width) / 2, height - 160,
                    width=logo_width, height=logo_height, preserveAspectRatio=True)

    # Title
    c.setFont("Helvetica-Bold", 26)
    c.drawCentredString(width / 2, height - 180, "Certificate of Participation")

    # Body text
    text = c.beginText(100, height - 240)
    text.setFont("Helvetica", 14)
    text.setLeading(20)
    body_lines = [
        "This is to proudly certify that",
        f"{name}",
        f"has been awarded this certificate in recognition of his/her valuable presence and wholehearted participation in {event}, organized by Chandigarh University.",
        "",
        "During the course of this program, he/she has exhibited remarkable enthusiasm, sincerity, and dedication.",
        "His/Her willingness to learn, active involvement, and positive attitude have contributed significantly to the success of the event.",
        "",
        "This certificate is a testimony of his/her genuine efforts and constructive engagement, which have left a lasting impression.",
        "We truly appreciate the commitment, discipline, and energy demonstrated throughout the activity.",
        "",
        "We extend our warmest congratulations and best wishes for his/her continued personal, academic, and professional growth,",
        "and hope that this achievement will inspire further accomplishments in the future."
    ]
    for line in body_lines:
        text.textLine(line)
    c.drawText(text)

    # Signatures
    c.setFont("Helvetica-Bold", 12)
    c.drawString(100, 60, "Dr. Vipin Sharma (HOD)")
    c.drawString(width - 300, 60, "Dr. Divya Dang (Deputy HOD)")

    # Date (dynamic)
    today = datetime.date.today().strftime("%d-%m-%Y")
    c.drawRightString(width - 60, 60, f"Date: {today}")

    c.save()
    return file_name


# ---------------- STREAMLIT UI ---------------- #
st.title("🎓 Blockchain-based Student Certificate Verification")

if "blockchain" not in st.session_state:
    st.session_state.blockchain = Blockchain()

menu = ["Add Certificate", "View Blockchain", "Verify Certificate"]
choice = st.sidebar.selectbox("Menu", menu)

if choice == "Add Certificate":
    st.subheader("Add a new certificate")
    name = st.text_input("Student Name")
    uid = st.text_input("Student UID (mandatory)")
    event = st.text_input("Event / Course")

    if st.button("Generate & Add to Blockchain"):
        if not name or not uid:
            st.error("Name and UID are mandatory!")
        else:
            data = {"name": name, "uid": uid, "event": event}
            st.session_state.blockchain.add_block(data)

            cert_file = generate_certificate(name, uid, event)
            with open(cert_file, "rb") as f:
                st.download_button("⬇️ Download Certificate", f, file_name=cert_file)
            st.success("Certificate added to blockchain!")

elif choice == "View Blockchain":
    st.subheader("Blockchain Viewer")
    for block in st.session_state.blockchain.chain:
        st.json({
            "Index": block.index,
            "Timestamp": block.timestamp,
            "Data": block.data,
            "Hash": block.hash,
            "Previous Hash": block.previous_hash
        })

elif choice == "Verify Certificate":
    st.subheader("Verify a Certificate")
    name = st.text_input("Enter Student Name")
    uid = st.text_input("Enter Student UID")

    if st.button("Verify"):
        found, block = st.session_state.blockchain.verify_certificate(name, uid)
        if found:
            st.success("✅ Certificate Verified!")
            st.json(block.data)
        else:
            st.error("❌ Certificate Not Found!")
