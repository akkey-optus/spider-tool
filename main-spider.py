# 引入requests库 发送HTTP请求
import requests
# 引入BeautifulSoup库 解析HTML页面
from bs4 import BeautifulSoup
# 引入urljoin函数 处理相对URL
from urllib.parse import urljoin
# 引入json库 处理JSON数据
import json
# 创建images目录 用于保存下载的图片
import os
# csv
import csv
#可视化
import pandas as pd
import matplotlib.pyplot as plt

# 请求网址
base_url = 'https://books.toscrape.com/'

# 伪装响应头
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36 Edg/145.0.0.0'
}

#伪装请求内容
params = {
    # 'q': 'python',
    # 'page': 1
}
#添加超时时间，防止请求长时间无响应
timeout = 10


# 发送GET请求 获取网页内容
def get_books():
    # 存储书籍信息的列表
    cards = []
    try:
        response = requests.get(base_url, headers=headers,timeout=timeout, params=params)

        # 打印响应状态码
        print('响应状态码：', response.status_code)
        response.raise_for_status()  # 如果响应状态码不是200，会抛出HTTPError异常
        print('请求成功！')
        # 打印响应内容
        html = response.text
        soup = BeautifulSoup(html, 'html.parser')
        # 提取书籍标题
        book_cards = soup.find_all('article', class_='product_pod')
        for card in book_cards:
            img_tag = card.find('img')
            a_tag = card.find('h3').find('a')
            price_tag = card.find('p', class_='price_color')
            
            img_url = urljoin(base_url, img_tag.get('src')) if img_tag else None
            if img_tag and img_tag.has_attr('alt'):
                title = img_tag['alt']
            else:
                title = a_tag.get('title') if a_tag else None
            price = price_tag.get_text(strip=True) if price_tag else None
            link = urljoin(base_url, a_tag.get('href')) if a_tag and a_tag.has_attr('href') else None

            # 构建书籍信息字典
            card_item = {
                'title': title, 
                'price': price,
                'img_url': img_url,
                "link": link
            }
            cards.append(card_item)
        print(f'共提取到{len(cards)}本书籍信息。')
    except requests.RequestException as e:
        print('请求失败：', e)
    return cards

#批量下载图片
def download_images(cards, folder='./images'):
    os.makedirs(folder, exist_ok=True)
  
    for i,card in enumerate(cards,start=1):
        img_url = card['img_url']
        if img_url:
            try:
                img_response = requests.get(img_url, headers=headers, timeout=timeout)
                if img_response.status_code == 200:
                    # 从URL中提取图片文件名
                    img_filename = f'{i}_{img_url.split("/")[-1]}'
                    # 保存图片到本地
                    img_path = os.path.join(folder, img_filename)
                    with open(img_path, 'wb') as img_file:
                        img_file.write(img_response.content)
                    print(f"已下载图片：{img_filename}")
                else:
                    print(f"无法下载图片，状态码：{img_response.status_code}")
            except requests.RequestException as e:
                print(f"下载图片失败：{e}")

# 批量下载视频
def download_videos(cards, folder='./videos'):
    os.makedirs(folder, exist_ok=True)
  
    for i,card in enumerate(cards,start=1):
        video_url = card['video_url']
        if video_url:
            try:
                video_response = requests.get(video_url, headers=headers, timeout=20)
                if video_response.status_code == 200:
                    # 从URL中提取视频文件名
                    video_filename = f'{i}_{video_url.split("/")[-1]}'
                    # 保存视频到本地
                    video_path = os.path.join(folder, video_filename)
                    with open(video_path, 'wb') as video_file:
                        video_file.write(video_response.content)
                    print(f"已下载视频：{video_filename}")
                else:
                    print(f"无法下载视频，状态码：{video_response.status_code}")
            except requests.RequestException as e:
                print(f"下载视频失败：{e}")

#保存到json文件
def save_to_json(cards, file_path='./books.json'):
    
    with open(file_path, 'w', encoding='utf-8') as f:
        # text 写法
        # for item in cards:
        # f.write(f"{item}\n")    
   
        # json写法
        json.dump(cards, f, ensure_ascii=False, indent=4)
    print('数据已保存到books.json文件中！')


#保存到csv文件
def save_to_csv(cards, file_path='./books.csv'):
   
    with open(file_path, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=['title', 'price', 'img_url', 'link'])
        writer.writeheader()
        writer.writerows(cards)

    print('数据已保存到 books.csv')

#csv写法
def read_from_csv(file_path='./books.csv'):
    df = pd.read_csv(file_path)
    print(df)
    print(df['price'])
    print(df.info())

# 可视化价格分布
def visualize_price_distribution(cards,file_path='./books.csv'):
    # prices = []
    # for card in cards:
    #     price_text = card['price']
    #     if price_text:
    #         try:
    #             price_value = float(price_text.replace('£', '').strip())
    #             prices.append(price_value)
    #         except ValueError:
    #             print(f"无法解析价格：{price_text}")

    # if prices:
    #     plt.hist(prices, bins=20, edgecolor='black')
    #     plt.title('Price Distribution of Books')
    #     plt.xlabel('Price (£)')
    #     plt.ylabel('Frequency')
    #     plt.grid(axis='y', alpha=0.75)
    #     plt.show()
    # else:
    #     print("没有有效的价格数据可供可视化。")
    df = pd.read_csv('./books.csv')
    df['price'] = df['price'].str.replace('£', '', regex=False).astype(float)

    top10 = df.sort_values(by='price', ascending=False).head(10)

    plt.figure(figsize=(12, 6))
    plt.bar(top10['title'], top10['price'])
    plt.xticks(rotation=60, ha='right')
    plt.title('Top 10 Most Expensive Books')
    plt.xlabel('Book Title')
    plt.ylabel('Price')
    plt.tight_layout()
    plt.show()

# 主函数
def main():
    cards = get_books()
    if cards:
        #download_images(cards)
        #download_videos(cards)
        save_to_json(cards)
        save_to_csv(cards)
        read_from_csv()
        visualize_price_distribution(cards)

if __name__ == '__main__':
    main()