import customtkinter as ctk
from tkinter import messagebox, Canvas
import threading
from data_generator import generate_patient_data
import copy
from simulation import HospitalSimulation
from analytics import plot_comparison, get_summary_report, export_to_excel
import os
from PIL import Image

ctk.set_appearance_mode("Light")
ctk.set_default_color_theme("blue")

class TriageApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Smart Hospital Triage Simulation")
        self.geometry("1200x800")
        
        self.setup_ui()
        self.simulation_results = []
        self.graph_data = []
        
    def setup_ui(self):
        # Header
        self.header_frame = ctk.CTkFrame(self, fg_color="#00ACC1", corner_radius=0)
        self.header_frame.pack(fill="x")
        self.header_label = ctk.CTkLabel(self.header_frame, text="🏥 Smart Hospital Triage Dashboard", font=("Helvetica", 28, "bold"), text_color="white")
        self.header_label.pack(pady=20)

        # Main Layout
        self.main_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # Left Control Panel
        self.control_frame = ctk.CTkFrame(self.main_frame, width=300, corner_radius=15)
        self.control_frame.pack(side="left", fill="y", padx=(0, 20))
        
        ctk.CTkLabel(self.control_frame, text="Simulation Parameters", font=("Helvetica", 18, "bold")).pack(pady=15)

        # Inputs
        self.patient_count = self.create_input(self.control_frame, "Patient Count:", "500")
        self.doctor_count = self.create_input(self.control_frame, "Doctor Count:", "5")
        self.lambda_rate = self.create_input(self.control_frame, "Arrival Rate (λ):", "0.5")

        ctk.CTkLabel(self.control_frame, text="System Type:").pack(anchor="w", padx=20, pady=(10,0))
        self.system_type = ctk.CTkComboBox(self.control_frame, values=["ALL (Compare)", "FIFO", "Priority", "Smart"])
        self.system_type.pack(fill="x", padx=20, pady=5)

        self.animation_var = ctk.BooleanVar(value=True)
        self.anim_checkbox = ctk.CTkCheckBox(self.control_frame, text="Live Animation (Human Speed)", variable=self.animation_var, fg_color="#43A047")
        self.anim_checkbox.pack(padx=20, pady=15, anchor="w")

        self.run_btn = ctk.CTkButton(self.control_frame, text="▶ Run Simulation", command=self.start_simulation, fg_color="#43A047", hover_color="#2E7D32", font=("Helvetica", 16, "bold"), height=40)
        self.run_btn.pack(fill="x", padx=20, pady=20)

        self.export_btn = ctk.CTkButton(self.control_frame, text="💾 Export to Excel", command=self.export_data, state="disabled", fg_color="#FF9800", hover_color="#F57C00")
        self.export_btn.pack(fill="x", padx=20, pady=5)

        self.progress_label = ctk.CTkLabel(self.control_frame, text="Ready", text_color="gray")
        self.progress_label.pack(pady=20)

        # Right TabView
        self.tabview = ctk.CTkTabview(self.main_frame)
        self.tabview.pack(side="right", fill="both", expand=True)
        
        self.tab_anim = self.tabview.add("Live Telemetry")
        self.tab_results = self.tabview.add("Results & Analytics")
        self.tab_charts = self.tabview.add("Charts")

        self.setup_animation_tab()
        self.setup_results_tab()
        self.setup_charts_tab()

    def create_input(self, parent, label_text, default_val):
        ctk.CTkLabel(parent, text=label_text).pack(anchor="w", padx=20, pady=(10,0))
        entry = ctk.CTkEntry(parent)
        entry.insert(0, default_val)
        entry.pack(fill="x", padx=20, pady=5)
        return entry

    def setup_animation_tab(self):
        # KPI Row
        self.kpi_frame = ctk.CTkFrame(self.tab_anim, fg_color="transparent")
        self.kpi_frame.pack(fill="x", pady=(10, 20))
        
        # Grid config
        self.kpi_frame.columnconfigure((0,1,2), weight=1)
        
        self.kpi_queue = self.create_kpi_card(self.kpi_frame, "Total Queue Size", "0", 0)
        self.kpi_critical = self.create_kpi_card(self.kpi_frame, "Critical Waiting", "0", 1, color="#F44336")
        self.kpi_docs = self.create_kpi_card(self.kpi_frame, "Active Doctors", "0", 2, color="#43A047")

        # Canvas for Graph
        self.canvas_frame = ctk.CTkFrame(self.tab_anim)
        self.canvas_frame.pack(fill="both", expand=True, padx=10, pady=10)
        ctk.CTkLabel(self.canvas_frame, text="Live Queue Length Oscilloscope", font=("Helvetica", 14, "bold")).pack(pady=5)
        
        self.canvas = Canvas(self.canvas_frame, bg="#263238", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True, padx=10, pady=10)
        self.draw_hospital_static()

        # Utilization Bar
        self.util_frame = ctk.CTkFrame(self.tab_anim, fg_color="transparent")
        self.util_frame.pack(fill="x", pady=10, padx=20)
        ctk.CTkLabel(self.util_frame, text="Hospital Utilization:", font=("Helvetica", 12)).pack(side="left", padx=10)
        self.util_bar = ctk.CTkProgressBar(self.util_frame, progress_color="#F44336", fg_color="#E0E0E0")
        self.util_bar.pack(side="left", fill="x", expand=True)
        self.util_bar.set(0)

    def create_kpi_card(self, parent, title, value, col, color="#1976D2"):
        card = ctk.CTkFrame(parent, fg_color="#F5F5F5", corner_radius=10)
        card.grid(row=0, column=col, padx=10, sticky="ew")
        ctk.CTkLabel(card, text=title, font=("Helvetica", 12), text_color="#757575").pack(pady=(10, 0))
        val_label = ctk.CTkLabel(card, text=value, font=("Helvetica", 28, "bold"), text_color=color)
        val_label.pack(pady=(0, 10))
        return val_label

    def draw_hospital_static(self):
        self.canvas.delete("all")
        self.canvas.create_text(400, 150, text="Press Run to monitor telemetry...", font=("Courier", 16), fill="#81C784")

    def setup_results_tab(self):
        # We will draw the table dynamically in finish_simulation
        self.results_placeholder = ctk.CTkLabel(self.tab_results, text="Run a simulation to see results here.", font=("Helvetica", 16), text_color="gray")
        self.results_placeholder.pack(expand=True)

    def setup_charts_tab(self):
        self.img_label = ctk.CTkLabel(self.tab_charts, text="Charts will appear here after run.")
        self.img_label.pack(fill="both", expand=True, padx=10, pady=10)

    def update_animation(self, current_time, queue_sevs, docs_status, processed):
        queue_len = len(queue_sevs)
        critical_count = sum(1 for sev in queue_sevs if sev == "HIGH")
        total_docs = len(docs_status)
        busy_docs = sum(1 for d in docs_status if d["busy"])
        
        # Update KPIs
        self.kpi_queue.configure(text=str(queue_len))
        self.kpi_critical.configure(text=str(critical_count))
        
        base_docs = int(self.doctor_count.get())
        if total_docs > base_docs:
            self.kpi_docs.configure(text=f"{total_docs} (+{total_docs - base_docs})")
        else:
            self.kpi_docs.configure(text=str(total_docs))
            
        # Update Utilization
        utilization = busy_docs / total_docs if total_docs > 0 else 0
        self.util_bar.set(utilization)
        
        # Update Graph Data
        self.graph_data.append(queue_len)
        if len(self.graph_data) > 100:
            self.graph_data.pop(0)
            
        self.draw_live_graph()
        
    def draw_live_graph(self):
        self.canvas.delete("all")
        w = self.canvas.winfo_width()
        h = self.canvas.winfo_height()
        
        # Define margins
        margin_left = 40
        margin_bottom = 30
        margin_top = 25
        margin_right = 20
        
        graph_w = w - margin_left - margin_right
        graph_h = h - margin_bottom - margin_top
        
        if graph_w <= 0 or graph_h <= 0:
            return
            
        max_val = max(20, max(self.graph_data)) if self.graph_data else 20
        
        # Draw Y-axis (Queue Length)
        self.canvas.create_line(margin_left, margin_top, margin_left, h - margin_bottom, fill="#CFD8DC", width=2)
        # Draw X-axis (Time)
        self.canvas.create_line(margin_left, h - margin_bottom, w - margin_right, h - margin_bottom, fill="#CFD8DC", width=2)
        
        # Draw Y-axis Labels & Horizontal Grid
        for i in range(0, 5):
            y_val = max_val * (4 - i) / 4
            y_pos = margin_top + (i * graph_h / 4)
            # Grid line
            self.canvas.create_line(margin_left, y_pos, w - margin_right, y_pos, fill="#37474F", dash=(2,2))
            # Text label
            self.canvas.create_text(margin_left - 10, y_pos, text=f"{int(y_val)}", fill="#B0BEC5", anchor="e", font=("Helvetica", 10))
            
        # Draw X-axis Labels & Vertical Grid
        for i in range(0, 5):
            x_val = -100 + (i * 25) # -100, -75, -50, -25, 0
            x_pos = margin_left + (i * graph_w / 4)
            # Vertical Grid line
            self.canvas.create_line(x_pos, margin_top, x_pos, h - margin_bottom, fill="#37474F", dash=(2,2))
            # Text label
            label_text = "Now" if i == 4 else str(x_val)
            self.canvas.create_text(x_pos, h - margin_bottom + 10, text=label_text, fill="#B0BEC5", anchor="n", font=("Helvetica", 10))
            
        # Draw Axis Titles
        self.canvas.create_text(margin_left, margin_top - 15, text="Queue Length (Patients)", fill="#81C784", font=("Helvetica", 10, "bold"), anchor="w")
        self.canvas.create_text(w / 2, h - margin_bottom + 25, text="Time (Simulation Updates)", fill="#81C784", font=("Helvetica", 10, "bold"))

        if not self.graph_data:
            return
            
        points = []
        step_x = graph_w / max(1, len(self.graph_data) - 1) if len(self.graph_data) > 1 else graph_w
        
        for i, val in enumerate(self.graph_data):
            x = margin_left + (i * step_x)
            y = margin_top + graph_h - (val / max_val) * graph_h
            points.append(x)
            points.append(y)
            
        if len(points) >= 4:
            self.canvas.create_line(*points, fill="#00E676", width=3, smooth=True)

    def on_simulation_tick(self, current_time, queue_sevs, docs_status, processed):
        # Safely update GUI from thread
        self.after(0, self.update_animation, current_time, queue_sevs, docs_status, processed)

    def start_simulation(self):
        self.run_btn.configure(state="disabled")
        self.export_btn.configure(state="disabled")
        self.progress_label.configure(text="Simulating... please wait", text_color="#F57C00")
        self.tabview.set("Live Telemetry")
        self.graph_data = [] # Reset graph
        
        thread = threading.Thread(target=self.run_process)
        thread.start()

    def run_process(self):
        try:
            num_patients = int(self.patient_count.get())
            num_doctors = int(self.doctor_count.get())
            l_rate = float(self.lambda_rate.get())
            mode = self.system_type.get()
            do_anim = self.animation_var.get()

            # Generate Data
            patients = generate_patient_data(num_patients, arrival_rate_lambda=l_rate)
            
            self.simulation_results = []
            strat_type = "ALL" if mode == "ALL (Compare)" else mode
            
            if strat_type == "ALL":
                for s in ["FIFO", "Priority", "Smart"]:
                    # Create a deepcopy of patients so strategies don't overwrite each other's wait times
                    patients_copy = copy.deepcopy(patients)
                    self.after(0, lambda current_s=s: self.progress_label.configure(text=f"Simulating... Running {current_s}"))
                    
                    # Only animate the last one or Smart
                    do_anim_current = do_anim if s == "Smart" else False
                    cb = self.on_simulation_tick if do_anim_current else None
                    
                    sim = HospitalSimulation(patients_copy, num_doctors, strategy=s, ui_callback=cb, do_anim=do_anim_current)
                    res = sim.run()
                    self.simulation_results.append(res)
            else:
                patients_copy = copy.deepcopy(patients)
                sim = HospitalSimulation(patients_copy, num_doctors, strategy=strat_type, ui_callback=self.on_simulation_tick, do_anim=do_anim)
                res = sim.run()
                self.simulation_results.append(res)

            # Analytics
            self.after(0, lambda: self.progress_label.configure(text="Generating Charts..."))
            plot_comparison(self.simulation_results)
            
            self.after(0, self.finish_simulation)
            
        except Exception as e:
            import traceback
            traceback.print_exc()
            self.after(0, lambda: messagebox.showerror("Error", str(e)))
            self.after(0, lambda: self.run_btn.configure(state="normal"))
            self.after(0, lambda: self.progress_label.configure(text="Error occurred", text_color="red"))

    def finish_simulation(self):
        self.progress_label.configure(text="Completed Successfully ✨", text_color="#388E3C")
        self.run_btn.configure(state="normal")
        self.export_btn.configure(state="normal")
        
        self.tabview.set("Results & Analytics")
        self.draw_results_table()
        
        # Show comparison plot
        img_path = "results/wait_time_comparison.png"
        if os.path.exists(img_path):
            img = Image.open(img_path)
            # CustomTkinter CTkImage
            ctk_img = ctk.CTkImage(light_image=img, dark_image=img, size=(900, 650))
            self.img_label.configure(image=ctk_img, text="")
            self.img_label.image = ctk_img

    def draw_results_table(self):
        # Clear existing widgets in tab_results
        for widget in self.tab_results.winfo_children():
            widget.destroy()
            
        title = ctk.CTkLabel(self.tab_results, text="📊 Simulation Results Summary", font=("Helvetica", 22, "bold"), text_color="#00838F")
        title.pack(pady=(20, 20))
        
        table_frame = ctk.CTkFrame(self.tab_results, fg_color="transparent")
        table_frame.pack(fill="x", padx=40)
        
        headers = ["Strategy", "Avg Wait (min)", "Critical Wait", "Max Queue", "Utilization", "Throughput"]
        
        # Draw Headers
        for col, text in enumerate(headers):
            lbl = ctk.CTkLabel(table_frame, text=text, font=("Helvetica", 14, "bold"), fg_color="#00ACC1", text_color="white", corner_radius=6, height=40)
            lbl.grid(row=0, column=col, padx=2, pady=2, sticky="ew")
            table_frame.grid_columnconfigure(col, weight=1)
            
        # Draw Data Rows
        for row, res in enumerate(self.simulation_results, start=1):
            bg_color = "#FFFFFF" if row % 2 == 0 else "#F5F5F5"
            text_color = "#424242"
            
            # Make "Smart" row stand out
            if res['strategy'] == "Smart":
                bg_color = "#E8F5E9"
                text_color = "#2E7D32"
                
            data = [
                res['strategy'],
                f"{res['avg_wait']:.2f}",
                f"{res['avg_critical_wait']:.2f}",
                str(res['max_queue']),
                f"{res['utilization']:.2%}",
                f"{res['throughput']:.3f}"
            ]
            
            for col, text in enumerate(data):
                font = ("Helvetica", 13, "bold") if res['strategy'] == "Smart" else ("Helvetica", 13)
                lbl = ctk.CTkLabel(table_frame, text=text, font=font, fg_color=bg_color, text_color=text_color, corner_radius=6, height=35)
                lbl.grid(row=row, column=col, padx=2, pady=2, sticky="ew")

    def export_data(self):
        if not self.simulation_results:
            return
        self.progress_label.configure(text="Exporting...", text_color="#1976D2")
        export_to_excel(self.simulation_results)
        self.progress_label.configure(text="Exported to results/ 📂", text_color="#388E3C")
        messagebox.showinfo("Export Successful", "Patient data has been successfully exported to Excel files in the 'results' folder.")

if __name__ == "__main__":
    app = TriageApp()
    app.mainloop()
