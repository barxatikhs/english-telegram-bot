print ("Hello, World")

import math

print("🎯 КАЛЬКУЛЯТОР ПЛОЩАДИ ФИГУР")
print("=" * 30)

while True:
    print("\nВыберите фигуру:")
    print("1 - Круг")
    print("2 - Прямоугольник") 
    print("3 - Треугольник")
    print("0 - Выход")
    
    choice = input("Ваш выбор: ")
    
    if choice == "1":
        # Площадь круга
        radius = float(input("Введите радиус круга: "))
        area = math.pi * radius ** 2
        print(f"📐 Площадь круга: {area:.2f}")
        
    elif choice == "2":
        # Площадь прямоугольника
        length = float(input("Введите длину: "))
        width = float(input("Введите ширину: "))
        area = length * width
        print(f"📏 Площадь прямоугольника: {area:.2f}")
        
    elif choice == "3":
        # Площадь треугольника
        base = float(input("Введите основание: "))
        height = float(input("Введите высоту: "))
        area = 0.5 * base * height
        print(f"🔺 Площадь треугольника: {area:.2f}")
        
    elif choice == "0":
        print("👋 До свидания!")
        break
        
    else:
        print("❌ Неверный выбор! Попробуйте снова.")