"""
            ***----------------------------------------------------------------------------------------***
                ***------------------------ DUMELANG means GREETINGS! ~ G-CODE -----------------------***
                     ***------------------------------------------------------------------------***

            "NETWORK METRE APP" Version 1.0.0
"""

import ttkbootstrap as ttk
from ttkbootstrap.style import Style
import time
from threading import Thread
import psutil
import ping3 as ping
from socks import HTTPError
import speedtest


class NetworkTrafficMetre(ttk.Window):

    def __init__(self):
        super().__init__(themename="cosmo")

        self.title("Network Traffic Metre")
        self.iconbitmap("./network_traffic_metre/Logo-iconbitmap.ico")
        self.geometry("360x290")
        self.resizable(False, False)

        # ------------------------------------------------ DEFAULT SETTINGS --------------------------------------------

        self.system_network_interfaces: [str] = ['WiFi', 'Ethernet']
        self.user_selected_interface: str = ''

        self.current_interface = ttk.StringVar()
        self.is_connected: bool = False

        self.session_uptime_log = ttk.StringVar()
        self.session_uptime_log.set("00:00:00")

        self.after_id = ttk.StringVar()

        self.elapsed_time: int = 0
        self.starting_time: float = 0.0

        self.network_speed_update_interval: int = 300

        self.stop_executing: bool = False
        self.resume_session: bool = False

        # -------------------------------------------------- WIDGETS --------------------------------------------------

        self.app_master_container = ttk.Frame(master=self)
        self.app_master_container.pack(fill="both", expand=True)

        # INTERFACE RADIOBUTTONS

        self.interfaces_master_container = ttk.Frame(master=self.app_master_container)
        self.interfaces_master_container.pack()

        self.wifi_button = ttk.Radiobutton(master=self.interfaces_master_container, text='WiFi Connection',
                                           value= self.system_network_interfaces[0], variable=self.current_interface)
        self.wifi_button.pack(side="left", fill="x", expand=True, pady=5, padx=(5, 20))

        self.ethernet_button = ttk.Radiobutton(master=self.interfaces_master_container, text='Ethernet Connection',
                                               value= self.system_network_interfaces[1],
                                               variable=self.current_interface)
        self.ethernet_button.pack(side="left", fill="x", expand=True, pady=5, padx=(20, 5))

        # LATENCY, UPLOADED & DOWNLOADED TRAFFIC WIDGETS

        self.app_child_container_one = ttk.Frame(master=self.app_master_container)
        self.app_child_container_one.pack()

        # LATENCY
        self.latency_master_container = ttk.Frame(master=self.app_child_container_one)
        self.latency_master_container.pack(side="left", fill="x", expand=True, pady=10, padx=5)

        self.latency_metre = ttk.Label(master=self.latency_master_container, text='---s', font="-size 18")
        self.latency_metre.pack()

        self.latency_label = ttk.Button(master=self.latency_master_container, text='NETWORK SPEED', bootstyle="dark")
        self.latency_label.pack()

        # UPLOAD
        self.upload_master_container = ttk.Frame(master=self.app_child_container_one)
        self.upload_master_container.pack(side="left", fill="x", expand=True, pady=10, padx=5)

        self.upload_metre = ttk.Label(master=self.upload_master_container, text='---MB', font="-size 18")
        self.upload_metre.pack()

        self.upload_label = ttk.Button(master=self.upload_master_container, text='UPLOADED', bootstyle="dark")
        self.upload_label.pack()

        # DOWNLOAD
        self.download_master_container = ttk.Frame(master=self.app_child_container_one)
        self.download_master_container.pack(side="left", fill="x", expand=True, pady=10, padx=5)

        self.download_metre = ttk.Label(master=self.download_master_container, text="---MB", font="-size 18")
        self.download_metre.pack()

        self.download_label = ttk.Button(master=self.download_master_container, text='DOWNLOADED', bootstyle="dark")
        self.download_label.pack()

        # BANDWIDTH, CONSUMPTION & UPTIME WIDGETS

        self.app_child_container_two = ttk.Frame(master=self.app_master_container)
        self.app_child_container_two.pack()

        # BANDWIDTH
        self.bandwidth_master_container = ttk.Frame(master=self.app_child_container_two)
        self.bandwidth_master_container.pack(side="left", fill="x", expand=True, pady=10, padx=5)

        self.bandwidth_metre = ttk.Label(master=self.bandwidth_master_container, text=f'--MB/S', font="-size 18")
        self.bandwidth_metre.pack()

        self.bandwidth_label = ttk.Button(master=self.bandwidth_master_container, text='BANDWIDTH', bootstyle="dark",
                                          width=12)
        self.bandwidth_label.pack()

        # UPTIME
        self.uptime_master_container = ttk.Frame(master=self.app_child_container_two)
        self.uptime_master_container.pack(side="left", fill="x", expand=True, pady=10, padx=5)

        self.uptime_metre = ttk.Label(master=self.uptime_master_container, textvariable=self.session_uptime_log,
                                      font="-size 18")
        self.uptime_metre.pack()

        self.uptime_label = ttk.Button(master=self.uptime_master_container, text='UPTIME', bootstyle="dark", width=12)
        self.uptime_label.pack(expand=True)

        # TOTAL CONSUMPTION
        self.total_consumption_master_container = ttk.Frame(master=self.app_child_container_two)
        self.total_consumption_master_container.pack(side="left", fill="x", expand=True, pady=10, padx=5)

        self.total_consumption_metre = ttk.Label(master=self.total_consumption_master_container, text='---MB',
                                                 font="-size 18")
        self.total_consumption_metre.pack()

        self.total_consumption_label = ttk.Button(master=self.total_consumption_master_container, text='TOTAL USAGE',
                                                  bootstyle="dark")
        self.total_consumption_label.pack()

        # NETWORK STATUS WIDGET

        self.network_status_master_container = ttk.Frame(master=self.app_master_container, bootstyle="dark")
        self.network_status_master_container.pack(fill="x", pady=5, expand=True)

        self.network_status_label = ttk.Label(master=self.network_status_master_container, text='WAITING',
                                              foreground="#FFFFFF", background="#343a40", font='Helvetica 20 bold')
        self.network_status_label.pack()

        # CONTROLS - START / STOP

        start_stop_button_style = Style()
        start_stop_button_style.configure("Bold.TButton", font=('Arial', 10, "bold"))

        self.controls_master_container = ttk.Frame(master=self.app_master_container)
        self.controls_master_container.pack()

        self.start_stop_label = ttk.Button(master=self.controls_master_container, text='START', bootstyle="primary",
                                           width=10, command=lambda:self.app_entry_point(), style="Bold.TButton")
        self.start_stop_label.pack(side="left", fill="x", expand=True, pady=(0, 12), padx=5)

    # -------------------------------------------------- METHODS --------------------------------------------------

    def app_entry_point(self) -> None:

        """
            App starting point - initiates the timer and other settings. Also invokes the requisite methods to get
            the app running.
            :return: None
        """

        self.starting_time: float = time.monotonic()
        self.stop_executing: bool = False

        self.get_network_interface()

        if not self.current_interface.get(): # IN CASE THE USER HAS NOT CHOSEN A NETWORK INTERFACE - SELECT WI-FI.
            self.current_interface.set(self.system_network_interfaces[0])

        self.start_stop_label.configure(text='STOP', command=self.stop_execution, style="Bold.TButton")

        Thread(target=self.network_latency_test, daemon=True).start()

        self.app_main_loop()
        self.update_network_alive_widgets()

        Thread(target=self.network_bandwidth, daemon=True).start()

    def get_network_interface(self) -> str:

        """
            Match user selected interface to system network interface(Linux, Windows & macOS)
            :return: A string of the network interface to use when fetching network statistics.
        """

        system_interfaces = psutil.net_io_counters(pernic=True).keys()

        if self.current_interface.get():
            user_chosen_interface = self.current_interface.get()
        else:
            user_chosen_interface = self.system_network_interfaces[0]

        for interface in system_interfaces:
            if user_chosen_interface == 'WiFi':
                if (interface in 'Wi-Fi' and ('eth' or 'enp'  or 'ens' or 'eno' or 'wlan' or 'wlp4s' or 'wlx') or
                        'en' in interface):
                    self.user_selected_interface = interface
                    self.current_interface.set(self.system_network_interfaces[0])
                    self.ethernet_button.configure(state='disabled')
                    return self.user_selected_interface

            elif user_chosen_interface == 'Ethernet':
                if 'Ethernet' or ('wlan' or 'wlp4s' or 'wlx') or 'en' in interface:
                    self.user_selected_interface = interface
                    self.current_interface.set(self.system_network_interfaces[1])
                    self.wifi_button.configure(state='disabled')
                    return self.user_selected_interface

    def stop_execution(self) -> None:

        """
            Toggle the switch between running and pausing the app.
            :return: None
        """

        self.stop_executing: bool = True

    def network_latency_test(self, check_connection: bool = None) -> [str, None]:

        """
            Test the bi-directional speed of our network (i.e. RTT - round trip between client and host in seconds)
            :param check_connection: For checking internet connectivity only (without updating the widgets). We use the
                                     result to stay updated on the connectivity status in-expensively.
            :return: Either a string representing our network speed in seconds or None in case of timeout / no internet.
        """

        try:
            latency_rate = ping.ping(dest_addr="google.com", unit="s")

            if check_connection and latency_rate:
                return True
            elif check_connection and latency_rate in [False, None]:
                return False

            latency: str = f'{round(latency_rate, 1)}s' if latency_rate else '---'

            self.latency_metre.configure(text=f'{latency}')

            return latency

        except [HTTPError, OSError]:
            return None

    def app_main_loop(self) -> None:

        """
            The main method. Runs the app from 'start' until 'stop', keeping all the widgets and settings up to date.
            :return: None
        """

        Thread(target=self.update_connectivity_status, daemon=True).start()

        if self.is_connected:
            text: str = 'ONLINE'
            boot_style: str = 'success'
            background: str = "#3fb618"
        else:
            text: str = 'OFFLINE'
            boot_style: str = 'danger'
            background: str = "#ff0039"

        self.update_network_alive_widgets()

        self.network_status_label.configure(text=text, bootstyle=boot_style, background=background)

        Thread(target=self.uptime_monitor, daemon=True).start()
        Thread(target=self.network_consumption_monitoring, daemon=True).start()

        if self.stop_executing:
            self.after_cancel(self.after_id.get())
            self.start_stop_label.configure(text='START', command=lambda: self.app_entry_point())
            self.resume_session = True
        else:
            self.after_id.set(self.after(100, self.app_main_loop))

    def update_connectivity_status(self) -> None:

        """
            Monitor the state of our internet connection.
            :return: None
        """

        if self.network_latency_test(check_connection=True):
            self.is_connected: bool = True
        else:
            self.is_connected: bool = False

    def uptime_monitor(self) -> None:

        """
            For monitoring the uptime of the network. It starts and stops on button click - it is not affected by the
            network status.
            :return: None
        """

        if self.resume_session:
            self.starting_time = time.monotonic() - self.elapsed_time  # ADJUST FOR THE TIME LOST DURING STOPPAGE
            self.resume_session = False
        else:
            self.elapsed_time: float = time.monotonic() - self.starting_time # TRIGGER THE TIMER ON INITIAL RUN. ALSO,
            # UPDATE FOR LATER USE IN CASE OF STOPPAGE

        total_seconds: int = int(self.elapsed_time)

        hours_elapsed: int = total_seconds // 3600
        minutes_elapsed: int = (total_seconds % 3600) // 60
        seconds_elapsed: int = total_seconds % 60

        if seconds_elapsed == 2:  # 2ND & FINAL UPDATE BEFORE THE 5-MINUTE INTERVALS UPDATES
            Thread(target=self.network_latency_test, daemon=True).start()

        self.session_uptime_log.set(f"{hours_elapsed:02d}:{minutes_elapsed:02d}:{seconds_elapsed:02d}")

        if int(self.elapsed_time) == self.network_speed_update_interval: # THE 5-MINUTE INTERVALS TO UPDATE OUR LATENCY
            Thread(target=self.network_latency_test, daemon=True).start()
            self.network_speed_update_interval += 300

    def network_consumption_monitoring(self) -> None:

        """
            Track the amount of data used -and being used- as Bytes Sent (Upload), Bytes Received (Download) & the
            total bytes consumed (Upload+Download).
            :return: None.
        """
        try:
            network_statistics = psutil.net_io_counters(pernic=True).get(self.user_selected_interface, None)
            statistics_as_megabytes = round(network_statistics.bytes_sent / 1_000_000, 1), round(
                network_statistics.bytes_recv / 1_000_000, 1)

            self.upload_metre.configure(text=f'{statistics_as_megabytes[0]}MB')
            self.download_metre.configure(text=f'{statistics_as_megabytes[1]}MB')
            self.total_consumption_metre.configure(
                text=f'{round(statistics_as_megabytes[0] + statistics_as_megabytes[1])}MB')
        except AttributeError:
            pass

    def update_network_alive_widgets(self) -> None:

        """
            For updating the colour coded widgets to the current network connection status.
            :return: None
        """

        network_alive_widgets = [
                                self.network_status_master_container, self.latency_metre,
                                self.latency_label, self.upload_metre, self.upload_label,
                                self.download_metre, self.download_label, self.bandwidth_metre,
                                self.bandwidth_label, self.uptime_metre, self.uptime_label,
                                self.total_consumption_metre, self.total_consumption_label,
                               ]

        if self.is_connected:
            for widget in network_alive_widgets:
                widget.configure(bootstyle="success")
        else:
            for widget in network_alive_widgets:
                widget.configure(bootstyle="danger")

    def network_bandwidth(self) -> None:

        """
            Fetch network upload and download bandwidth, sum them to get the overall network bandwidth
            (i.e. Network workload capability).
            :return: None
        """

        try:
            speed_test = speedtest.Speedtest()
            bandwidth: float = (speed_test.download()+speed_test.upload()) / 1_000_000 # CONVERT BYTES TO MEGABYTES
            self.bandwidth_metre.configure(text=f'{round(bandwidth)}MB/s')
        except speedtest.ConfigRetrievalError:
            pass
