from hub import light_matrix, port
import motor_pair, distance_sensor, runloop, color_sensor, color

# Motor pair
PAIR = motor_pair.PAIR_1
motor_pair.pair(PAIR, port.B, port.A)

# Settings
STOP_DISTANCE = 300    # Stop distance in mm
START_DISTANCE = 400# Start distance in mm
STEP = 50            # Check delay in ms

stopped = False #Variable used in main and handle_color function

ROUTE = [
    (1000, 400, 400),# Forward
    (1000, 400, 400),# Forward
    (1000, 400, 400),# Forward
    (800, 400, 400), # Forward
    (600, 300, -400),#Rigth
]


async def handle_color(image, target): #Lego robots stops moving and displays image when it in, def colorsensor detects yellow or red 
    global stopped
    stopped = True
    motor_pair.stop(PAIR)
    light_matrix.show_image(image)
    await runloop.sleep_ms(5000)
    light_matrix.clear()
    while color_sensor.color(port.E) == target:
        await runloop.sleep_ms(100)
    stopped = False


async def colorsensor(): #Lego robot always checks colorsensor value/color and displays sad image in ligth_matrix when red and happy face when colorsensor reads yellow
    while True:
        scanner = color_sensor.color(port.E)
        if scanner == color.YELLOW:
            await handle_color(light_matrix.IMAGE_HAPPY, color.YELLOW)
        elif scanner == color.RED:
            await handle_color(light_matrix.IMAGE_ANGRY, color.RED)
        await runloop.sleep_ms(50)


def is_blocked(d, was_blocked): # Distance sensor uses variable START_Distance and STOP_Distance for when the robot is going to stop or move
    if d == -1:
        return False
    if was_blocked:
        return d < START_DISTANCE
    return d < STOP_DISTANCE

#Main runloop: Lego robot drives pre planned route, stops when colorsensor reads yellow or red or 
#when distance sensor is readling a distance set in variable STOP_DISTANCE
async def main(): 
    motor_pair.stop(PAIR)
    blocked = False

    while True: 
        for duration, left, right in ROUTE:
            elapsed = 0 # Using elapsed to controll how long the while loop will run 
            while elapsed < duration: #runs while loop until durations from the ROUTE becomes bigger than elapsed value
                d = distance_sensor.distance(port.F)
                blocked = is_blocked(d, blocked)  

                if stopped or blocked: # stopped or blocked is a variable in is_blocked and def handle color earlier 
                    motor_pair.stop(PAIR)
                    await runloop.sleep_ms(100)
                    continue

                motor_pair.move_tank(PAIR, left, right)
                await runloop.sleep_ms(STEP)
                elapsed += STEP #adds STEP value to elapsed 

        motor_pair.stop(PAIR)


runloop.run(main(), colorsensor())
