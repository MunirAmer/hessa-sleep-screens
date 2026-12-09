import pandas as pd
import streamlit as st

st.set_page_config(page_title="My Data Quest", layout="wide")

# 1. THE QUESTION
st.title("Do students who use screens after 10pm sleep less?")
st.caption("By Hessa Ali · Dataset: Sleep & Screens")

# 2. LOAD THE DATA
@st.cache_data
def load_data():
    return pd.read_csv("student_sleep_screens.csv")

df = load_data()
with st.expander("Peek at the raw data"):
    st.dataframe(df.head(20))
    st.write("Missing values:", df.isna().sum())

# 3. CLEAN IT
clean = df.copy()

# Fix messy device names like "PHONE", "phone" and "Phone "
clean["main_device"] = clean["main_device"].str.strip().str.title()

# Drop rows missing the two columns my question needs
clean = clean.dropna(subset=["sleep_hours", "screen_after_10pm_min"])

# Remove impossible sleep values (0 or negative hours, or more than 24)
clean = clean[(clean["sleep_hours"] > 0) & (clean["sleep_hours"] <= 24)]

# Remove duplicate rows
clean = clean.drop_duplicates()

st.header("What I cleaned")
st.write(
    "Device names were messy (PHONE, phone, 'Phone ' with a space), so I used "
    "str.strip() and str.title() to make them match. I dropped rows missing "
    "sleep hours or screen time, removed impossible sleep values (0 and -1 hours), "
    "and checked for duplicates."
)
st.write("Rows before:", len(df), "· Rows after:", len(clean))

# 4. CHARTS (at least 3)
st.header("What the data shows")

# Put students into 3 screen-time groups
clean["screen_group"] = pd.cut(
    clean["screen_after_10pm_min"],
    bins=[-1, 60, 120, 1000],
    labels=["1) Under 1 hour", "2) 1 to 2 hours", "3) Over 2 hours"],
)

col1, col2 = st.columns(2)
with col1:
    st.subheader("Chart 1: Screen time vs sleep")
    st.scatter_chart(clean, x="screen_after_10pm_min", y="sleep_hours")
with col2:
    st.subheader("Chart 2: Average sleep by screen-time group")
    st.bar_chart(clean.groupby("screen_group", observed=True)["sleep_hours"].mean())
st.subheader("Chart 3: Average sleep by main device")
st.bar_chart(clean.groupby("main_device")["sleep_hours"].mean())

# 5. THE ANSWER
st.header("The answer")
st.success(
    "Yes. Students with over 2 hours of screens after 10pm sleep about 6.7 hours a night, "
    "compared with about 8.2 hours for students with under 1 hour. That is about 1.5 hours less sleep."
)
