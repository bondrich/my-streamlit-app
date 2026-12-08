import pandas as pd
import streamlit as st
from api_service import extract_items, get_public_data, get_total_count

st.set_page_config(
    page_title="우체국 제로페이 가맹점 조회",
    page_icon="🏪",
    layout="wide"
)

st.title("🏪 우체국 제로페이 가맹점 조회")

# --------------------------------
# 검색 조건
# --------------------------------
with st.container(border=True):

    col1, col2 = st.columns([2, 1])

    with col1:
        store_name = st.text_input(
            "가맹점 상호명",
            placeholder="검색할 가맹점 이름"
        )

    with col2:
        num_of_rows = st.selectbox(
            "조회 건수",
            [10, 20, 50, 100, 200],
            index=0
        )

    page_no = st.number_input(
        "페이지 번호",
        min_value=1,
        value=1
    )

    search_btn = st.button(
        "데이터 조회",
        type="primary",
        use_container_width=True
    )


# --------------------------------
# API 호출
# --------------------------------
if search_btn:
    try:
        with st.spinner("데이터 조회 중..."):

            result = get_public_data(
                page_no=int(page_no),
                num_of_rows=num_of_rows,
                store_name=store_name.strip()
            )

            items = extract_items(result)

            total_count = get_total_count(result)

        if items:
            df = pd.DataFrame(items)

            # 컬럼명 한글 변환
            column_names = {
                "FRCS_KORN_NM": "상호명",
                "CMPN_ZIP": "우편번호",
                "BZPL_ADDR": "사업장주소",
                "CONM_NM": "가맹점명",
                "FRCS_TELNO1": "전화번호1",
                "FRCS_TELNO2": "전화번호2",
                "FRCS_TELNO3": "전화번호3",
                "REG_YMD": "등록일자",
                "BZCDT_NM": "업종",
                "ITEM_NM": "취급품목",
                "ILND_FRCS_YN": "도서지역가맹점여부"
            }

            df = df.rename(columns=column_names)

            # 전화번호 합치기
            phone_cols = [
                "전화번호1",
                "전화번호2",
                "전화번호3"
            ]

            if all(col in df.columns for col in phone_cols):

                df["전화번호"] = (
                    df[phone_cols]
                    .fillna("")
                    .astype(str)
                    .agg("-".join, axis=1)
                )

                df = df.drop(columns=phone_cols)

            st.success("조회가 완료되었습니다.")

            # 데이터 요약
            col1, col2 = st.columns(2)

            col1.metric("전체 가맹점 수", f"{int(total_count):,}개")
            col2.metric("현재 조회 건수", f"{len(df):,}개")

            # 데이터 출력
            st.subheader("📋 가맹점 목록")

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

            # CSV 다운로드
            csv_data = df.to_csv(
                index=False,
                encoding="utf-8-sig"
            )

            st.download_button(
                "📥 CSV 다운로드",
                data=csv_data,
                file_name="zeropay_stores.csv",
                mime="text/csv"
            )

        else:
            st.warning("조회된 가맹점이 없습니다.")

    except Exception as e:
        st.error(f"API 호출 오류: {e}")
