import picar_4wd as fc

Track_line_speed = 20

def Track_line():
    gs_list = fc.get_grayscale_list()
    line_status = fc.get_line_status(900, gs_list)
    if line_status == 0:
        fc.forward(Track_line_speed)
    elif line_status == -1:
        fc.turn_left(Track_line_speed)
    elif line_status == 1:
        fc.turn_right(Track_line_speed)
    else:
        fc.stop()

if __name__=='__main__':
    try:
        while True:
            Track_line()
    finally:
        fc.stop()
        print('Program stop')