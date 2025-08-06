"""
This is 'Main': Our App Entry Point.
"""

from network_traffic_metre import network_traffic_metre

def main():
    network_metre = network_traffic_metre.NetworkTrafficMetre()
    network_metre.mainloop()


if __name__ == "__main__":
    main()
