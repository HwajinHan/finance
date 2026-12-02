import os
import json
import requests

def main():
    apt_id = "29981"
    target_area = "59"  # 전용 59.91㎡

    url = f"https://api.kbland.kr/land-complex/complex/mpriByType?단지기본일련번호={apt_id}"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
        "Referer": f"https://kbland.kr/c/{apt_id}",
        "Origin": "https://kbland.kr"
    }

    res = requests.get(url, headers=headers, timeout=15)
    res.raise_for_status()
    data = res.json()

    raw_data = data.get("dataBody", {}).get("data")
    items = raw_data if isinstance(raw_data, list) else next(
        (v for v in (raw_data or {}).values() if isinstance(v, list) and v), []
    )

    selected = next(
        (item for item in items if str(item.get("전용면적", item.get("공급면적", ""))).startswith(target_area)),
        items[0]
    )

    price_man = int(str(selected.get("매매일반평균가", "0")).replace(",", "").strip())
    base_date = str(selected.get("시세기준년월일", selected.get("기준년월일", ""))).strip()
    formatted_date = (
        f"{base_date[2:4]}.{base_date[4:6]}.{base_date[6:8]}"
        if len(base_date) == 8 else "KB시세"
    )

    result = {
        "apt_id": apt_id,
        "area": str(selected.get("전용면적", target_area)),
        "price_won": price_man * 10000,
        "date": formatted_date,
        "source": "KB시세"
    }

    os.makedirs("docs/finance", exist_ok=True)
    with open("docs/finance/house_price.json", "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    print("✅ 업데이트 완료:", result)

if __name__ == "__main__":
    main()
