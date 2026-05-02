import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import os

def plot_comparison(results_list, output_dir="results"):
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    fig, axs = plt.subplots(2, 2, figsize=(16, 12))
    df = pd.DataFrame(results_list)
    
    priority_res = next((r for r in results_list if r['strategy'] == "Priority"), None)
    smart_res = next((r for r in results_list if r['strategy'] == "Smart"), None)
    colors = {"HIGH": "red", "MEDIUM": "orange", "LOW": "blue"}
    
    # 1. Top-Left: Priority Scatter
    if priority_res:
        ax = axs[0, 0]
        patients = priority_res['patients']
        x = [p.arrival_time for p in patients]
        y = [p.wait_time for p in patients]
        c = [colors[p.severity.name] for p in patients]
        ax.scatter(x, y, c=c, alpha=0.6, s=30)
        ax.set_title("Priority System: Starvation Effect", fontsize=14, pad=10)
        ax.set_xlabel("Arrival Time (min)")
        ax.set_ylabel("Wait Time (min)")
        ax.grid(True, alpha=0.3)
    else:
        axs[0, 0].set_visible(False)
        
    # 2. Top-Right: Smart Scatter
    if smart_res:
        ax = axs[0, 1]
        patients = smart_res['patients']
        x = [p.arrival_time for p in patients]
        y = [p.wait_time for p in patients]
        c = [colors[p.severity.name] for p in patients]
        ax.scatter(x, y, c=c, alpha=0.6, s=30)
        ax.set_title("SMART System: Fair Aging & Fast Service", fontsize=14, pad=10)
        ax.set_xlabel("Arrival Time (min)")
        ax.set_ylabel("Wait Time (min)")
        ax.grid(True, alpha=0.3)
    else:
        axs[0, 1].set_visible(False)
        
    # 3. Bottom-Left: Time-Series Queue Length
    ax = axs[1, 0]
    for res in results_list:
        qh = res.get('queue_history', [])
        if qh:
            x_time = [item[0] for item in qh]
            y_queue = [item[1] for item in qh]
            ax.plot(x_time, y_queue, label=res['strategy'], alpha=0.8, linewidth=2)
    ax.set_title("Queue Length History (Surge Capacity Impact)", fontsize=14, pad=10)
    ax.set_xlabel("Simulation Time (min)")
    ax.set_ylabel("Number of Patients in Queue")
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    # 4. Bottom-Right: Avg Wait Bar Chart
    ax = axs[1, 1]
    sns.barplot(x="strategy", y="avg_wait", hue="strategy", data=df, palette="viridis", ax=ax, legend=False)
    ax.set_title("Average Waiting Time by Strategy", fontsize=14, pad=10)
    ax.set_ylabel("Avg Wait Time (minutes)")
    
    plt.tight_layout(pad=4.0)
    plt.savefig(f"{output_dir}/wait_time_comparison.png", dpi=120)
    plt.close()

    # 3. Utilization vs Strategy
    plt.figure(figsize=(10, 6))
    sns.barplot(x="strategy", y="utilization", hue="strategy", data=df, palette="coolwarm", legend=False)
    plt.title("Doctor Utilization by Strategy")
    plt.ylabel("Utilization %")
    plt.ylim(0, 1.1)
    plt.savefig(f"{output_dir}/utilization_comparison.png")
    plt.close()
    
    # 4. Scaling analysis (requires multiple runs with different patient counts)
    # This will be handled in the experiment runner
    
def plot_scaling(scaling_results, output_dir="results"):
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    df = pd.DataFrame(scaling_results)
    
    plt.figure(figsize=(12, 7))
    sns.lineplot(x="num_patients", y="avg_wait", hue="strategy", marker="o", data=df)
    plt.title("Waiting Time vs System Scale")
    plt.xlabel("Number of Patients")
    plt.ylabel("Avg Waiting Time")
    plt.xscale('log')
    plt.grid(True)
    plt.savefig(f"{output_dir}/scaling_analysis.png")
    plt.close()

def get_summary_report(results_list):
    report = "### Simulation Summary\n\n"
    report += "| Strategy | Avg Wait | Critical Wait | Max Queue | Utilization | Throughput |\n"
    report += "|----------|----------|---------------|-----------|-------------|------------|\n"
    for r in results_list:
        report += f"| {r['strategy']} | {r['avg_wait']:.2f} | {r['avg_critical_wait']:.2f} | {r['max_queue']} | {r['utilization']:.2%} | {r['throughput']:.3f} |\n"
    return report

def export_to_excel(results_list, output_dir="results"):
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    for res in results_list:
        strategy = res['strategy']
        patients = res['patients']
        
        # Convert objects to dictionaries
        data = []
        for p in patients:
            data.append({
                "Patient ID": p.id,
                "Arrival Time (min)": round(p.arrival_time, 2),
                "Severity": p.severity.name,
                "Heart Rate": p.heart_rate,
                "Service Duration (min)": round(p.service_time, 2),
                "Wait Time (min)": round(p.wait_time, 2),
                "Total Time in Hospital (min)": round(p.total_time_in_hospital, 2)
            })
            
        df = pd.DataFrame(data)
        excel_path = os.path.join(output_dir, f"patient_data_{strategy}.xlsx")
        df.to_excel(excel_path, index=False)
        print(f"Exported data to {excel_path}")
