import streamlit as st
import requests

st.set_page_config(page_title = "Кредитный классификатор")

st.title("Кредитный классификатор")

with st.sidebar:
    
    st.write("""
    Модель оценивает вероятность одобрения кредита на основе:
    - Возраста
    - Дохода
    - Суммы кредита
    - Кредитного рейтинга
    - Опыта работы
    - Пола
    - Образования
    - Типа занятости
    """)
    st.write("---")
    st.write("Статус сервера:")
    
    try:
        response = requests.get("http://localhost:8000/", timeout = 2)

        if response.status_code == 200:
            st.success("Сервер работает")

    except:
        st.error("Сервер не работает. Перезапусти через: **uvicorn api:app --reload**")

with st.form("credit_form"):
    st.subheader("Введите данные заёмщика")
    
    col1, col2 = st.columns(2)
    
    with col1:
        age = st.number_input("Возраст (лет)", min_value = 18, max_value = 100, value = 30, step = 1)
        
        income = st.number_input("Доход в год ($)", min_value = 0.0, value = 50000.0, step = 1000.0, format = "%.2f")
        
        loan_amount = st.number_input("Запрашиваемая сумма кредита ($)", min_value = 0.0, value = 20000.0, step = 1000.0, format = "%.2f")
        
        credit_score = st.number_input("Кредитный рейтинг (300-850)", min_value = 300, max_value = 850, value = 650, step = 5)
    
    with col2:
        years_exp = st.number_input("Опыт работы (лет)", min_value = 0, max_value = 50, value = 5, step = 1)
        
        gender = st.selectbox("Пол", options = [("Мужчина", 1), ("Женщина", 0)], format_func = lambda x: x[0])[1]
        
        education = st.selectbox("Образование", options = [("Среднее образование", 0), ("Бакалавриат", 1), ("Магистратура", 2), ("Кандидат / Доктор наук", 3)],
                                 format_func = lambda x: x[0])[1]
        
        employment = st.selectbox("Тип занятости", options = [("Безработный", 0), ("Самозанятый", 1), ("Наёмный работник", 2)],
                                  format_func = lambda x: x[0])[1]
        
    submitted = st.form_submit_button("Получить решение", type = "primary")

if submitted:
    
    data = {"Age": age,
            "Income": income,
            "LoanAmount": loan_amount,
            "CreditScore": credit_score,
            "YearsExperience": years_exp,
            "Gender": gender,
            "Education": education,
            "EmploymentType": employment}
    
    with st.spinner():
        
        try:
            response = requests.post("http://localhost:8000/predict", json = data)
            
            if response.status_code == 200:
                result = response.json()
                st.subheader("Решение")
                st.info(f"**{result['message']}**")
                
        except requests.exceptions.ConnectionError:
            st.error("""Ошибка""")