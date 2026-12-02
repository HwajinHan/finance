import os
import json
import requests

def fetch_from_kbland(apt_id, target_area):
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
        "Referer": f"https://kbland.kr/c/{apt_id}",
        "Origin": "https://kbland.kr",
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "ko-KR,ko;q=0.9,en-US;q=0.8"
    }

    # 시도할 KB부동산 내부 API 후보 2가지
    endpoints = [
        f"https://api.kbland.kr/land-price/price/fastPriceInfo?단지기본일련번호={apt_id}",
        f"https://api.kbland.kr/land-complex/complex/mpriByType?단지기본일련번호={apt_id}"
    ]

    for url in endpoints:
        try:
            res = requests.get(url, headers=headers, timeout=15)
            print(f"[{url}] 상태코드: {res.status_code}")
            data = res.json()
            body = data.get("dataBody", {})
            raw_data = body.get("data")

            # 응답이 리스트인 경우와 딕셔너리 내부 리스트인 경우 모두 처리
            items = []
            if isinstance(raw_data, list):
                items = raw_data
            elif isinstance(raw_data, dict):
                for v in raw_data.values():
                    if isinstance(v, list) and len(v) > 0:
                        items = v
                        break

            if not items:
                print(f"응답 구조 확인용 로그: {str(data)[:300]}")
                continue

            selected = next(
                (item for item in items if str(item.get("전용면적", item.get("공급면적", ""))).startswith(target_area)),
                items[0]
            )

            # 시세 키 후보 탐색 (매매일반평균가 / 일반평균가 / 매매평균가)
            price_man = 0
            for key in ["매매일반평균가", "일반평균가", "매매평균가", "매매하한가"]:
                val = str(selected.get(key, "0")).replace(",", "").strip()
                if val.isdigit() and int(val) > 0:
                    price_man = int(val)
                    break

            if price_man > 0:
                base_date = str(selected.get("시세기준년월일", selected.get("기준년월일", ""))).strip()
                formatted_date = (
                    f"{base_date[2:4]}.{base_date[4:6]}.{base_date[6:8]}"
                    if len(base_date) == 8 else "KB시세"
                )
                return {
                    "apt_id": apt_id,
                    "area": str(selected.get("전용면적", target_area)),
                    "price_won": price_man * 10000,
                    "date": formatted_date,
                    "source": "KB시세"
                }
        except Exception as e:
            print(f"엔드포인트 호출 예외 ({url}): {e}")

    return None

def main():
    apt_id = "29981"
    target_area = "59"  # 전용면적 앞 2자리 (예: "59", "84")

    result = fetch_from_kbland(apt_id, target_area)

    if not result:
        raise ValueError("KB시세 응답에서 가격을 추출하지 못했습니다. 위 '응답 구조 확인용 로그'를 확인해 주세요.")

    os.makedirs("docs/finance", exist_ok=True)
    with open("docs/finance/house_price.json", "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    print("✅ 업데이트 완료:", result)

if __name__ == "__main__":
    main()
