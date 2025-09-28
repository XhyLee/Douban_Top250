import requests
import re
import csv

headers = {
    "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36"
}

rows = []

for i in range(0, 250, 25):
    # 添加参数 start=i 来实现翻页功能
    content = requests.get(f"https://movie.douban.com/top250?start={i}", headers=headers)
    resp = content.text
    content.encoding = "utf-8"

    movie_pattern = re.compile(
        r'''
        <div\ class="item">.*?
        <span\ class="title">(?P<chinese>[^<]+)</span>
        (?:                                                # 非捕获组：尝试匹配英文名
            <span\ class="title">
            (?:&nbsp;|\s)*                                 # 跳过开头的 &nbsp; 或空白
            (?P<english>[^<]+)                             # 捕获英文名（非 < 的任意字符）
            </span>
        )?
        .*?
        导演:\s*(?P<director>[^&<\n]+?)
        (?:&nbsp;|<br|主演:|)
        .*?
        (?P<year>\d{4})
        .*?
        <span\ class="rating_num"\ property="v:average">(?P<rating>\d+\.\d)</span>
        .*?
        <span>(?P<comments>\d+)人评价</span>
        ''',
        re.DOTALL | re.VERBOSE
    )

    matches = movie_pattern.finditer(resp)

    for match in matches:
        data = match.groupdict()
        # 清理英文名：去掉可能残留的 &nbsp; 或首尾空白
        english = data.get('english', '') or ''
        english = english.replace('&nbsp;', ' ').strip()
        english = re.sub(r'^\s+', '', english)

        rows.append([
            data['chinese'].strip(),
            english,
            data['director'].strip(),
            data['year'],
            data['rating'],
            data['comments']
        ])

# 写入 CSV
with open('movies.csv', 'w', encoding='utf-8', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(['中文名', '英文名', '导演', '上映年份', '评分', '评论人数'])
    writer.writerows(rows)

print("✅ 电影信息已成功保存到 movies.csv")