import tkinter as tk
from tkinter import *
from PIL import Image, ImageTk, ImageFilter
import requests, folium, webbrowser, os
from geopy.geocoders import Nominatim
from geopy.exc import GeocoderServiceError

class GeoTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("Geolocation Tracker - Dashboard")
        self.root.geometry("1366x768")
        self.root.config(bg="white")

        self.last_map_file = None  # store last generated map
        self.history = []          # store location history

        # ========== TOP BANNER IMAGE ==========
        img = Image.open(r"D:\Haxsoftwares Task 3\CollegeImages\Locationtracker.png")
        img = img.resize((1530, 150), Image.LANCZOS)
        self.photoimg = ImageTk.PhotoImage(img)
        fLabel = Label(self.root, image=self.photoimg, bd=0)
        fLabel.place(x=0, y=0, width=1530, height=150)

        # ========== BLUR BACKGROUND ==========
        img4 = Image.open(r"D:\Haxsoftwares Task 3\CollegeImages\locationbg.jpg")
        img4 = img4.resize((1366, 768), Image.LANCZOS)
        img4 = img4.filter(ImageFilter.GaussianBlur(3))
        self.photoimg4 = ImageTk.PhotoImage(img4)
        bgimg = Label(self.root, image=self.photoimg4)
        bgimg.place(x=0, y=130, width=1366, height=600)

        # ========== TITLE ==========
        self.create_shadow_text(bgimg, "🌍 GEOLOCATION TRACKER", 
                                font=("Helvetica", 30, "bold"), 
                                x=683, y=20)

        # ========= TRACK LOCATION BUTTON =========
        img5 = Image.open(r"D:\Haxsoftwares Task 3\CollegeImages\Locationtracker.png")
        img5 = img5.resize((250, 250), Image.LANCZOS)
        self.photoimg5 = ImageTk.PhotoImage(img5)

        track_btn_img = Button(bgimg, image=self.photoimg5, cursor="hand2",
                               command=self.open_tracker, bd=0, bg="white", activebackground="white")
        track_btn_img.place(x=550, y=190, width=250, height=160)

        track_btn_txt = Button(bgimg, text="Track Location", cursor="hand2",
                               font=("Helvetica", 16, "bold"),
                               bg="#1E3A8A", fg="white", activebackground="#3B82F6", activeforeground="white",
                               command=self.open_tracker, relief="flat")
        track_btn_txt.place(x=550, y=350, width=253, height=40)

        # ======== Sidebar ========
        self.create_sidebar()

    def create_shadow_text(self, parent, text, font, x, y):
        canvas = Canvas(parent, width=1366, height=60, bg="white", bd=0, highlightthickness=0)
        canvas.place(x=0, y=0)
        canvas.create_text(x+2, y+2, text=text, font=font, fill="gray")
        canvas.create_text(x, y, text=text, font=font, fill="red")

    def create_sidebar(self):
        sidebar = Frame(self.root, bg="white", width=20, height=600)
        sidebar.place(x=0, y=200)

        # Sidebar buttons with functions
        buttons = [
            ("📍", self.open_tracker),
            ("🗺️", self.open_last_map),
            ("🕒", self.show_history),
            ("⚙️", self.open_settings)
        ]
        for icon, cmd in buttons:
            btn = Button(sidebar, text=icon, font=("Arial", 18),
                         bg="white", fg="#555", relief="flat", cursor="hand2",
                         command=cmd)
            btn.pack(pady=20)

    # ---------- Sidebar Actions ----------
    def open_last_map(self):
        if self.last_map_file and os.path.exists(self.last_map_file):
            webbrowser.open(self.last_map_file)
        else:
            self.popup_message("No map found. Please track a location first!")

    def open_settings(self):
        self.popup_message("⚙ Settings coming soon!")

    def popup_message(self, msg):
        top = Toplevel(self.root)
        top.title("Message")
        top.geometry("300x150")
        Label(top, text=msg, font=("Arial", 12)).pack(expand=True)
        Button(top, text="OK", command=top.destroy).pack(pady=10)

    def show_history(self):
        if not self.history:
            self.popup_message("📌 No locations tracked yet.")
        else:
            msg = "\n".join(self.history[-5:])  # last 5 entries
            self.popup_message("Recent Locations:\n\n" + msg)

    # -------------------- Tracker Window --------------------
    def open_tracker(self):
        new_win = Toplevel(self.root)
        new_win.title("Track Location")
        new_win.geometry("450x500")
        new_win.config(bg="#E8F0F2")

        ip_label = Label(new_win, text="Enter IP / City Name:", font=("Arial", 12), bg="#E8F0F2")
        ip_label.pack(pady=10)

        ip_entry = Entry(new_win, font=("Arial", 12), width=28, bd=2, relief="groove", fg="gray")
        ip_entry.insert(0, "Enter IP / City Name...")  
        ip_entry.pack(pady=5)

        def on_entry_click(event):
            if ip_entry.get() == "Enter IP / City Name...":
                ip_entry.delete(0, "end")  
                ip_entry.config(fg="black")

        def on_focusout(event):
            if ip_entry.get() == "":
                ip_entry.insert(0, "Enter IP / City Name...")
                ip_entry.config(fg="gray")

        ip_entry.bind("<FocusIn>", on_entry_click)
        ip_entry.bind("<FocusOut>", on_focusout)

        result_label = Label(new_win, text="", font=("Arial", 12), bg="#E8F0F2", fg="#34495E")
        result_label.pack(pady=15)

        def track_location():
            query = ip_entry.get().strip()
            if not query:
                result_label.config(text="⚠ Please enter a valid IP or City name!")
                return

            if query.replace(".", "").isdigit():
                try:
                    url = f"https://ipinfo.io/{query}/json"
                    response = requests.get(url)
                    data = response.json()

                    if "loc" in data:
                        lat, lng = map(float, data["loc"].split(","))
                        city = data.get("city", "Unknown")
                        region = data.get("region", "Unknown")
                        country = data.get("country", "Unknown")

                        result_label.config(
                            text=f"Latitude: {lat}\nLongitude: {lng}\nLocation: {city}, {region}, {country}"
                        )

                        map_obj = folium.Map(location=[lat, lng], zoom_start=12)
                        folium.Marker([lat, lng], popup=f"{city}, {country}").add_to(map_obj)
                        self.last_map_file = "geolocation_map.html"
                        map_obj.save(self.last_map_file)
                        webbrowser.open(self.last_map_file)
                    else:
                        result_label.config(text="❌ Could not fetch location.")
                except Exception as e:
                    result_label.config(text=f"Error: {e}")
            else:
                try:
                    geolocator = Nominatim(user_agent="myGeotrackerApp")
                    location = geolocator.geocode(query, timeout=10)

                    if location:
                        lat, lng = location.latitude, location.longitude
                        result_label.config(
                            text=f"Latitude: {lat}\nLongitude: {lng}\nLocation: {location.address}"
                        )

                        map_obj = folium.Map(location=[lat, lng], zoom_start=12)
                        folium.Marker([lat, lng], popup=location.address).add_to(map_obj)
                        self.last_map_file = "geolocation_map.html"
                        map_obj.save(self.last_map_file)
                        webbrowser.open(self.last_map_file)
                    else:
                        result_label.config(text="❌ City not found.")

                except GeocoderServiceError:
                    result_label.config(text="❌ Geocoding service error. Try again later.")
                except Exception as e:
                    result_label.config(text=f"Error: {e}")

        def my_location():
            try:
                url = "https://ipinfo.io/json"
                response = requests.get(url)
                data = response.json()
                if "loc" in data:
                    lat, lng = map(float, data["loc"].split(","))
                    city = data.get("city", "Unknown")
                    country = data.get("country", "Unknown")
                    location_name = f"{city}, {country}"
                    self.display_result(result_label, lat, lng, location_name)
                else:
                    result_label.config(text="❌ Could not fetch your location.")
            except Exception as e:
                result_label.config(text=f"Error: {e}")

        track_btn = Button(new_win, text="Track Now", font=("Arial", 12, "bold"),
                           bg="#3498DB", fg="white", command=track_location)
        track_btn.pack(pady=10)

        my_loc_btn = Button(new_win, text="My Location", font=("Arial", 12, "bold"),
                            bg="green", fg="white", command=my_location)
        my_loc_btn.pack(pady=10)

    def display_result(self, result_label, lat, lng, location_name):
        result_label.config(text=f"Latitude: {lat}\nLongitude: {lng}\nLocation: {location_name}")
        map_obj = folium.Map(location=[lat, lng], zoom_start=12)
        folium.Marker([lat, lng], popup=location_name).add_to(map_obj)
        self.last_map_file = "geolocation_map.html"
        map_obj.save(self.last_map_file)
        webbrowser.open(self.last_map_file)
        self.history.append(location_name)


# ============= MAIN ============
if __name__ == "__main__":
    root = Tk()
    app = GeoTracker(root)
    root.mainloop()
