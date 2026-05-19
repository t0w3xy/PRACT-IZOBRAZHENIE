import os
import time
from PIL import Image
from multiprocessing import Pool, cpu_count

def create_test_images(num_images=10, size=(1920, 1080)):
    """Создание тестовых изображений программно"""
    os.makedirs("test_images", exist_ok=True)
    
    for i in range(num_images):
        img = Image.new('RGB', size, color=(i*25 % 255, i*45 % 255, i*75 % 255))
        img.save(f"test_images/img_{i}.jpg", quality=95)
    
    print(f"Создано {num_images} тестовых изображений в папке test_images/")
    return [f"test_images/img_{i}.jpg" for i in range(num_images)]

def process_single_image(args):
    """Обработка одного изображения"""
    input_path, output_dir = args
    
    try:
        with Image.open(input_path) as img:
            rotated = img.rotate(-90, expand=True)
            resized = rotated.resize((800, 600), Image.LANCZOS)
            gray = resized.convert('L')
            
            base_name = os.path.basename(input_path)
            output_name = f"out_{base_name}"
            output_path = os.path.join(output_dir, output_name)
            gray.save(output_path, quality=95)
            
            return True, input_path
    except Exception as e:
        return False, f"{input_path}: {str(e)}"

def sequential_processing(image_files, output_dir):
    """Последовательная обработка без распараллеливания"""
    print("\n ПОСЛЕДОВАТЕЛЬНАЯ ОБРАБОТКА")
    
    start_time = time.time()
    
    success_count = 0
    for img_file in image_files:
        success, _ = process_single_image((img_file, output_dir))
        if success:
            success_count += 1
    
    end_time = time.time()
    elapsed = end_time - start_time
    
    print(f"Обработано изображений: {success_count}/{len(image_files)}")
    print(f"Время выполнения: {elapsed:.3f} секунд")
    return elapsed

def parallel_processing(image_files, output_dir):
    """Обработка с использованием multiprocessing.Pool"""
    print("\n ПАРАЛЛЕЛЬНАЯ ОБРАБОТКА (multiprocessing.Pool) ")
    
    args_list = [(img_file, output_dir) for img_file in image_files]
    
    start_time = time.time()
    
    num_processes = cpu_count()
    print(f"Используется процессов: {num_processes}")
    
    with Pool(processes=num_processes) as pool:
        results = pool.map(process_single_image, args_list)
    
    end_time = time.time()
    elapsed = end_time - start_time
    
    success_count = sum(1 for success, _ in results if success)
    print(f"Обработано изображений: {success_count}/{len(image_files)}")
    print(f"Время выполнения: {elapsed:.3f} секунд")
    return elapsed

def main():
    output_dir = "processed"
    os.makedirs(output_dir, exist_ok=True)
    
    test_images_dir = "test_images"
    if os.path.exists(test_images_dir) and any(f.endswith('.jpg') for f in os.listdir(test_images_dir)):
        image_files = [os.path.join(test_images_dir, f) for f in os.listdir(test_images_dir) if f.endswith('.jpg')]
        print(f"Найдено {len(image_files)} существующих изображений в папке {test_images_dir}/")
    else:
        image_files = create_test_images(10)
    
    for f in os.listdir(output_dir):
        os.remove(os.path.join(output_dir, f))
    
    time_seq = sequential_processing(image_files, output_dir)
    
    for f in os.listdir(output_dir):
        os.remove(os.path.join(output_dir, f))
    
    time_par = parallel_processing(image_files, output_dir)
    
    print("\nСРАВНЕНИЕ")
    print(f"Последовательная обработка: {time_seq:.3f} сек")
    print(f"Параллельная обработка: {time_par:.3f} сек")
    print(f"Ускорение: {time_seq/time_par:.2f}x")

if __name__ == "__main__":
    main()