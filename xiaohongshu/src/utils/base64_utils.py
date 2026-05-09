import base64
import uuid


def main():
    import os
    import json

    # 指定目标文件夹路径
    folder_path = 'json_data/test'

    # 用于存储所有 JSON 文件的数据
    all_json_data = []

    # 遍历文件夹中的所有文件
    for filename in os.listdir(folder_path):
        # 检查文件是否为 JSON 文件
        if filename.endswith('.json'):
            # 构建完整的文件路径
            file_path = os.path.join(folder_path, filename)
            try:
                # 打开并读取 JSON 文件
                with open(file_path, 'r', encoding='utf-8') as file:
                    # 解析 JSON 数据
                    json_data = json.load(file)
                    # 将解析后的数据添加到列表中
                    all_json_data.append(json_data)
            except Exception as e:
                # 若读取或解析过程中出现错误，打印错误信息
                print(f"Error reading {file_path}: {e}")
    i = 0
    # 打印所有读取到的 JSON 数据
    for data in all_json_data:
        type = data.get("type")
        if type == "video":
            continue;
        image_url_base64_str = data.get("image_url_base64")
        if image_url_base64_str != '':
            image_url_base64list = image_url_base64_str.split(",")
            for image_url_base64 in image_url_base64list:
                # 解码Base64数据
                image_data = base64.b64decode(image_url_base64)
                # 生成唯一的文件名
                unique_filename = f"{i}_{uuid.uuid4()}.jpg"
                i+=1
                # 指定图片保存的文件夹路径
                save_folder = 'output_images'
                # 确保文件夹存在，如果不存在则创建
                if not os.path.exists(save_folder):
                    os.makedirs(save_folder)
                # 拼接完整的图片保存路径
                image_path = os.path.join(save_folder, unique_filename)
                # 打开文件并写入二进制数据
                with open(image_path, 'wb') as file:
                    file.write(image_data)

if __name__ == "__main__":
    main()
