import os
import json
import requests

def main():
    apt_id = "29981"
    target_area = "59"  # 실제 전용면적 앞 2자리로 변경 가능 (예: "59", "84")

    url = f"https://api.kbland.kr/land-price/price/fastPriceInfo?단지기본일련번호={apt_id}"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
        "Referer": f"https://kbland.kr/c/{apt_id}",
        "Origin": "https://kbland.kr"
    }

    res = requests.get(url, headers=headers, timeout=15)
    res.raise_for_status()
    data = res.json()

    items = data.get("dataBody", {}).get("data", [])
    if not items:
        raise ValueError("KB시세 응답 데이터가 비어 있습니다.")

    # 지정 면적 찾기 (없으면 첫 번째 평형 사용)
    selected = next(
        (item for item in items if str(item.get("전용면적", "")).startswith(target_area)),
        items[0]
    )

    kb_price_man = int(selected.get("매매일반평균가", 0))
    base_date = str(selected.get("시세기준년월일", ""))
    area_label = selected.get("전용면적", "")

    if kb_price_man <= 0:
        raise ValueError(f"유효하지 않은 시세 값: {selected}")

    formatted_date = (
        f"{base_date[2:4]}.{base_date[4:6]}.{base_date[6:8]}"
        if len(base_date) == 8 else "KB시세"
    )

    result = {
        "apt_id": apt_id,
        "area": area_label,
        "price_won": kb_price_man * 10000,
        "date": formatted_date,
        "source": "KB시세"
    }

    os.makedirs("docs/finance", exist_ok=True)
    with open("docs/finance/house_price.json", "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    print("✅ 업데이트 완료:", result)

if __name__ == "__main__":
    main()
