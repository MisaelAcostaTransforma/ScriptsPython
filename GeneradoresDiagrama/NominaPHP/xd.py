def process_data(value):
    if value > 10:
        result = value * 2
    elif value > 5:
        result = value + 5
    else:
        result = value
    
    for i in range(3):
        result += i
    
    return result

x = process_data(8)
print(x)