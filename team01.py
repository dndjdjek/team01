import streamlit as st

st.title("나의 웹 애플리케이션")
st.write("Streamlit 서버입니다.")

name = st.text_input("이름을 입력하세요.")

if st.button("확인"):
    st.write(f"{name}님 환영합니다!")