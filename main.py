from PIL import Image

#Чтение файла с координатами
def read_keys(filename):
    keys = [] #список координат
    try:
        file = open(filename, "r", encoding="utf-8")

        for line in file:
            line = line.strip()# убираем лишние пробелы
            # Удаляем скобки
            line = line.replace("(", "")
            line = line.replace(")", "")
            # Делим строку на x и y
            x, y = line.split(",")
            # Добавляем координаты в список
            keys.append((int(x), int(y)))
        file.close()

    except Exception:
        print("Ошибка: не удалось открыть файл ключей!")
    return keys

#1. Декодирование готового изображения
def decode_ready_image(image_name, keys):
    try:
        image = Image.open(image_name)
        pixels = image.load()#получаем доступ ко всем пикселям изображения

        text = ""
        # Проходим по координатам
        for x, y in keys:
            # Получаем цвет пикселя
            pixel = pixels[x, y]
            r = pixel[0]
            g = pixel[1]
            b = pixel[2]

            # Превращаем число в символ
            text += chr(b)
        print("\nСкрытый текст из изображения:")
        print(text)
    except Exception:
        print("Ошибка: не удалось декодировать изображение!")

#Перевод текста в биты
def text_to_bits(text):
    bits = ""

    data = text.encode("utf-8")
    for byte in data:
        bits += format(byte, "08b")
    return bits


#2. Кодирование текста
def encode_text(image_name, output_name, text, keys):
    try:
        image = Image.open(image_name)
        pixels = image.load()

        #Переводим текст в биты
        bits = text_to_bits(text)

        #Берем первый байт первого символа
        first_symbol = format(text.encode("utf-8")[0], "08b")
        print("\nБиты первого символа:")
        print(first_symbol)

        bit_index = 0 #счетчик позиции в строке битов

        print("\nИзменение пикселей:")
        # Проходим по координатам
        for i in range(len(keys)):
            if bit_index >= len(bits): #если все биты уже записаны
                break
            x, y = keys[i] #координаты текущего символа
            #Получаем цвет пикселя
            pixel = pixels[x, y]
            r = pixel[0]
            g = pixel[1]
            b = pixel[2]

            old_b = b #сохраняем старое значение синего

            # Берем 4 бита текста
            part = bits[bit_index:bit_index + 4]
            # Если битов остлось меньше 4 -> дополняем нулями
            if len(part) < 4:
                part = part.ljust(4, "0")

            number = int(part, 2)
            # Очищаем младшие 4 бита и записываем новые
            b = (b & 240) | number
            # Возвращаем пиксель
            pixels[x, y] = (r, g, b)

            print("Пиксель:", (x, y))
            print("Исходный B =", old_b)
            print("Новый B    =", b)
            print()

            bit_index += 4 #сдвигаемся на следующие биты текста
        # Сохраняем новое изображение
        image.save(output_name)
        print("Файл сохранен:", output_name)
    except Exception:
        print("Ошибка: не удалось закодировать текст!")


#Декодирование созданного изображения
def decode_text(image_name, keys, text):
    try:
        image = Image.open(image_name)
        pixels = image.load()

        bits = ""

        #Сколько байтов занимает исходный текст
        byte_count = len(text.encode("utf-8"))
        need_pixels = byte_count * 2

        for i in range(need_pixels):
            x, y = keys[i]

            pixel = pixels[x, y]
            r = pixel[0]
            g = pixel[1]
            b = pixel[2]

            last_bits = b & 15
            #Переводим число в 4 бита
            bits += format(last_bits, "04b")
        #Создаем массив байтов
        data = bytearray()

        for i in range(0, len(bits), 8):
            byte = bits[i:i + 8]
            data.append(int(byte, 2))

        result = data.decode("utf-8")
        print("\nДекодированный текст:")
        print(result)
    except Exception:
        print("Ошибка: не удалось декодировать текст!")


#Основная программа
def main():

    # Имена файлов
    keys_file = "keys33.txt"
    image_file = "new33.png"
    result_file = "result33.png"

    # Читаем ключи
    keys = read_keys(keys_file)

    if len(keys) == 0:
        print("Ошибка: ключи не загружены!")
        return

    print("ДЕКОДИРОВАНИЕ ГОТОВОГО ИЗОБРАЖЕНИЯ")
    decode_ready_image(image_file, keys)

    print("\nКОДИРОВАНИЕ ТЕКСТА")
    text = input("Введите текст для скрытия: ")
    if text == "":
        print("Ошибка: текст пустой!")
        return
    need_pixels = len(text.encode("utf-8")) * 2
    if need_pixels > len(keys):
        print("Ошибка: недостаточно координат!")
        return

    encode_text(image_file, result_file, text, keys)
    decode_text(result_file, keys, text)

if __name__ == "__main__":
    main()