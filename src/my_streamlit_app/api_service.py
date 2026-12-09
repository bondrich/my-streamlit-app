import requests
import streamlit as st


def get_public_data(page_no=1, num_of_rows=10, store_name=""):
    api_key = st.secrets["PUBLIC_DATA_API_KEY"]
    api_url = st.secrets["API_ENDPOINT"]

    params = {
        "ServiceKey": api_key,
        "pageNo": page_no,
        "numOfRows": num_of_rows
    }

    if store_name:
        params["CONM_NM"] = store_name

    response = requests.get(
        api_url,
        params=params,
        timeout=30
    )

    # print("===== 요청 정보 =====")
    # print("URL:", response.url)

    # print("\n===== 응답 정보 =====")
    # print("Status:", response.status_code)
    # print("Reason:", response.reason)

    # print("\n===== 응답 헤더 =====")
    # print(response.headers)

    # print("\n===== 응답 본문 =====")
    # print(response.text)

    # HTTP 오류확인
    response.raise_for_status()

    # JSON 응답
    data = response.json()

    # API 정상 응답 여부 확인
    header = data.get("response", {}).get("header", {})

    result_code = header.get("resultCode")
    result_msg = header.get("resultMsg")

    if result_code != "00":
        raise RuntimeError(
            f"API 오류: {result_code} / {result_msg}"
        )

    return data


def extract_items(data):
    items = (
        data.get("response", {})
            .get("body", {})
            .get("items", {})
            .get("item", [])
    )

    if isinstance(items, dict):
        items = [items]
    
    print(f'items: {items}')
    return items


def get_total_count(data):
    return (
        data.get("response", {})
            .get("body", {})
            .get("items", {})
            .get("totalCount", 0)
    )
