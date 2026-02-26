from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from dotenv import load_dotenv
import psycopg2
import os

# ===============================
# 🔐 Load Environment Variables
# ===============================
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise Exception("DATABASE_URL not found in .env file")


# ===============================
# 🗄️ Database Connection Function
# ===============================
def get_connection():
    return psycopg2.connect(
        DATABASE_URL,
        sslmode="require"  # Required for Supabase
    )


# ===============================
# 🚀 FastAPI App
# ===============================
app = FastAPI(title="Arjan Portfolio API")

# ===============================
# 🌐 CORS Configuration
# ===============================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =====================================================
# 1️⃣ GET PROJECTS
# =====================================================
@app.get("/projects")
def get_projects():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT id, project_no, project_name, project_photo,
               project_description, github_link,
               video_link, deployed_link, created_at
        FROM projects
        ORDER BY project_no;
    """)

    data = cur.fetchall()

    cur.close()
    conn.close()

    return data


# =====================================================
# 2️⃣ GET EXPERIENCE
# =====================================================
@app.get("/experience")
def get_experience():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT id, role, company, start_date, end_date,
               duration, responsibility, company_logo, created_at
        FROM experience
        ORDER BY start_date DESC;
    """)

    data = cur.fetchall()

    cur.close()
    conn.close()

    return data


# =====================================================
# 3️⃣ GET ACHIEVEMENTS
# =====================================================
@app.get("/achievements")
def get_achievements():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT id, photo, achievement_title,
               description, created_at
        FROM achievements
        ORDER BY created_at DESC;
    """)

    data = cur.fetchall()

    cur.close()
    conn.close()

    return data


# =====================================================
# 4️⃣ RESUME DOWNLOAD
# =====================================================
@app.get("/resume")
def download_resume():
    current_dir = os.path.dirname(os.path.abspath(__file__))
    file_path = os.path.join(current_dir, "resume.pdf")

    if not os.path.isfile(file_path):
        raise HTTPException(status_code=404, detail="Resume not found")

    return FileResponse(
        path=file_path,
        media_type="application/pdf",
        filename="Arjan_Pathan_Resume.pdf",
        headers={
            "Content-Disposition": "attachment; filename=Arjan_Pathan_Resume.pdf"
        }
    )


# =====================================================
# 5️⃣ ADMIN — ADD DATA (ANY TABLE)
# =====================================================
@app.post("/admin/add")
def add_data(table: str, data: dict):
    conn = get_connection()
    cur = conn.cursor()

    columns = ', '.join(data.keys())
    values = tuple(data.values())
    placeholders = ', '.join(['%s'] * len(values))

    query = f"INSERT INTO {table} ({columns}) VALUES ({placeholders})"

    cur.execute(query, values)
    conn.commit()

    cur.close()
    conn.close()

    return {"status": f"Data added to {table}"}


# =====================================================
# 6️⃣ ADMIN — DELETE DATA (ANY TABLE)
# =====================================================
@app.delete("/admin/delete")
def delete_data(table: str, record_id: int):
    conn = get_connection()
    cur = conn.cursor()

    query = f"DELETE FROM {table} WHERE id = %s"
    cur.execute(query, (record_id,))

    conn.commit()

    cur.close()
    conn.close()

    return {"status": f"Record deleted from {table}"}