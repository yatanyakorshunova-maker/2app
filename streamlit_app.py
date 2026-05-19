import streamlit as st
import requests
import pandas as pd
from datetime import datetime

API_URL = "http://localhost:8000"

st.set_page_config(page_title="AI HR Скринер", layout="wide")
st.title("AI HR Скринер")
st.header("Подбор кандидатов под вакансию")

st.divider()

# ==================== ИНИЦИАЛИЗАЦИЯ ====================
if "candidates" not in st.session_state:
    st.session_state.candidates = []
if "last_search" not in st.session_state:
    st.session_state.last_search = None

# ==================== БОКОВАЯ ПАНЕЛЬ ====================
with st.sidebar:
    st.header("Настройки фильтрации")
    
    min_age = st.number_input("Мин. возраст", value=None, placeholder="Не указано")
    max_age = st.number_input("Макс. возраст", value=None, placeholder="Не указано")
    min_exp = st.number_input("Мин. опыт (лет)", value=None, placeholder="Не указано")
    city_input = st.text_input("Город", placeholder="Например: Москва")
    
    pos_kw_input = st.text_input("Ключевые слова в должности", placeholder="Backend, Python")
    pos_kw = [kw.strip() for kw in pos_kw_input.split(",") if kw.strip()]
    
    skill_kw_input = st.text_input("Ключевые навыки", placeholder="Python, SQL, Docker")
    skill_kw = [kw.strip() for kw in skill_kw_input.split(",") if kw.strip()]
    
    st.divider()
    
    min_score = st.slider("Мин. процент совпадения", 0.0, 100.0, 15.0, 5.0)
    top_k = st.slider("Топ результатов", 5, 50, 20)
    
    st.caption(f"Бэкенд: {API_URL}")

# ==================== ОСНОВНАЯ ОБЛАСТЬ ====================
vacancy_text = st.text_area("Текст вакансии", height=150)
uploaded = st.file_uploader("Загрузите файл с резюме", type=["txt"])

if st.button("Запустить подбор", type="primary"):
    if not uploaded:
        st.error("Загрузите файл с резюме")
    else:
        files = {"resume_file": ("resumes.txt", uploaded.getvalue(), "text/plain")}
        if vacancy_text.strip():
            files["vacancy_file"] = ("vacancy.txt", vacancy_text.encode("utf-8"), "text/plain")
        
        data = {
            "top_k": str(top_k),
            "min_score": str(min_score)
        }
        if min_age:
            data["min_age"] = str(min_age)
        if max_age:
            data["max_age"] = str(max_age)
        if min_exp:
            data["min_experience"] = str(min_exp)
        if city_input:
            data["city"] = city_input
        if pos_kw:
            data["position_keywords"] = ",".join(pos_kw)
        if skill_kw:
            data["skills_keywords"] = ",".join(skill_kw)
        
        with st.spinner("Анализ..."):
            try:
                response = requests.post(f"{API_URL}/api/v1/match/advanced", files=files, data=data, timeout=300)
                if response.status_code == 200:
                    result = response.json()
                    st.session_state.candidates = result.get("top_candidates", [])
                    st.session_state.last_search = datetime.now()
                    st.rerun()
                else:
                    st.error(f"Ошибка {response.status_code}")
            except Exception as e:
                st.error(f"Ошибка: {e}")

# ==================== ОТОБРАЖЕНИЕ РЕЗУЛЬТАТОВ ====================
if st.session_state.candidates:
    # СОРТИРУЕМ КАНДИДАТОВ ПО УБЫВАНИЮ ПРОЦЕНТА
    sorted_candidates = sorted(st.session_state.candidates, key=lambda x: x.get("match_score", 0), reverse=True)
    
    st.success(f"Найдено {len(sorted_candidates)} кандидатов")
    
    # ========== ТАБЛИЦА С ПРОГРЕСС-БАРАМИ ==========
    st.subheader("Результаты поиска (от высокого процента к низкому)")
    
    for c in sorted_candidates:
        score = c.get("match_score", 0)
        name = c.get("name", "—")
        age = c.get("age", "—")
        city = c.get("city", "—")
        skills = c.get("skills", "—")[:50]
        
        col1, col2, col3, col4 = st.columns([2, 1, 1, 3])
        with col1:
            st.write(f"**{name}**")
        with col2:
            st.write(f"{age} лет")
        with col3:
            st.write(city)
        with col4:
            st.progress(score / 100, text=f"{score:.1f}%")
            st.caption(skills)
        st.divider()
    
    # ========== ДЕТАЛЬНАЯ ИНФОРМАЦИЯ ==========
    st.subheader("Детальная информация")
    
    for c in sorted_candidates:
        score = c.get("match_score", 0)
        name = c.get("name", "—")
        
        with st.expander(f"{name} — {score:.1f}%"):
            col1, col2 = st.columns(2)
            with col1:
                st.write(f"**Возраст:** {c.get('age', '—')}")
                st.write(f"**Город:** {c.get('city', '—')}")
                st.write(f"**Опыт:** {c.get('experience', '—')}")
            with col2:
                st.write(f"**Должность:** {c.get('desired_position', '—')}")
                st.write(f"**Зарплата:** {c.get('salary', '—')}")
                st.write(f"**Совпадение:** {score:.1f}%")
                st.progress(score / 100)
            
            if c.get('skills'):
                st.write(f"**Навыки:** {c.get('skills', '—')}")
            
            if c.get('education'):
                st.write(f"**Образование:** {c.get('education', '—')}")
    
    if st.session_state.last_search:
        st.caption(f"Последний поиск: {st.session_state.last_search.strftime('%d.%m.%Y %H:%M:%S')}")

st.divider()
st.caption("AI HR Скринер")