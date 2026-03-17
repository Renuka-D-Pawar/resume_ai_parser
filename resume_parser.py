import pdfplumber
import re
from skills import skills
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

model = SentenceTransformer('all-MiniLM-L6-v2')

def extract_text(file):
    text = ""
    with pdfplumber.open(file) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text
    return text



def extract_skills(text):

    text = text.lower()
    found = []

    for skill in skills:

        pattern = r"\b" + re.escape(skill) + r"\b"

        if re.search(pattern, text):
            found.append(skill)

    return found


def embedding_score(resume_text, jd_text):

    resume_embedding = model.encode(resume_text)

    jd_embedding = model.encode(jd_text)

    similarity = cosine_similarity(
        [resume_embedding],
        [jd_embedding]
    )[0][0]

    return round(similarity * 100,2)


def skill_gap(candidate_skills, jd_skills):

    missing = set(jd_skills) - set(candidate_skills)

    return list(missing)