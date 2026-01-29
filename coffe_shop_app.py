import tkinter as tk
from tkinter import ttk, messagebox
import random
from datetime import datetime
import json
import os

class CoffeeShopQueue:
    """Backend logic for queue management and wait time prediction"""
    
    def __init__(self):
        self.queue = []
        self.order_times = {
            "Espresso": 2,
            "Latte": 4,
            "Cappuccino": 3,
            "Americano": 2,
            "Mocha": 5,
            "Flat White": 3
        }
        self.completed_orders = []
        self.total_customers_served = 0
        
    def add_customer(self, name, order_type):
        """Add a new customer to the queue"""
        order_complexity = self.order_times.get(order_type, 3)
        customer = {
            "name": name,
            "order": order_type,
            "time_added": datetime.now().strftime("%H:%M:%S"),
            "estimated_time": order_complexity,
            "position": len(self.queue) + 1
        }
        self.queue.append(customer)
        return self.predict_wait_time()
    
    def predict_wait_time(self):
        """Predict wait time based on queue and rush hour"""
        if not self.queue:
            return 0
        
        total_time = sum(customer["estimated_time"] for customer in self.queue)
        queue_length = len(self.queue)
        
        # Rush hour multiplier (morning and lunch time)
        current_hour = datetime.now().hour
        rush_hour_multiplier = 1.5 if current_hour in [7, 8, 9, 12, 13, 17, 18] else 1.0
        
        # Add buffer time for queue management
        predicted_time = (total_time * rush_hour_multiplier) + (queue_length * 0.5)
        
        return round(predicted_time, 2)
    
    def process_order(self):
        """Process the first order in queue"""
        if self.queue:
            current = self.queue.pop(0)
            # Simulate realistic processing time with slight variation
            processing_time = current["estimated_time"] + random.uniform(-0.5, 1.0)
            current["actual_time"] = round(processing_time, 2)
            current["time_completed"] = datetime.now().strftime("%H:%M:%S")
            self.completed_orders.append(current)
            self.total_customers_served += 1
            return current
        return None
    
    def get_queue_info(self):
        """Return formatted queue information"""
        return self.queue.copy()
    
    def get_statistics(self):
        """Return system statistics"""
        avg_wait = 0
        if self.completed_orders:
            avg_wait = sum(order["actual_time"] for order in self.completed_orders) / len(self.completed_orders)
        
        return {
            "total_served": self.total_customers_served,
            "current_queue": len(self.queue),
            "avg_wait_time": round(avg_wait, 2)
        }


class CoffeeShopGUI:
    """Frontend GUI for the Coffee Shop Queue System"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("☕ Coffee Shop Queue Management System")
        self.root.geometry("700x650")
        self.root.configure(bg="#f5f5f5")
        
        # Initialize backend
        self.shop = CoffeeShopQueue()
        
        # Create GUI components
        self.create_widgets()
        self.update_display()
        
    def create_widgets(self):
        """Create all GUI widgets"""
        
        # Title Section
        title_frame = tk.Frame(self.root, bg="#6F4E37", height=80)
        title_frame.pack(fill=tk.X)
        
        title_label = tk.Label(
            title_frame, 
            text="☕ Coffee Shop Queue Manager",
            font=("Arial", 24, "bold"),
            bg="#6F4E37",
            fg="white"
        )
        title_label.pack(pady=20)
        
        # Input Section
        input_frame = tk.Frame(self.root, bg="#f5f5f5")
        input_frame.pack(pady=20)
        
        # Customer Name
        tk.Label(
            input_frame, 
            text="Customer Name:", 
            font=("Arial", 12),
            bg="#f5f5f5"
        ).grid(row=0, column=0, padx=10, pady=10, sticky="w")
        
        self.name_entry = tk.Entry(input_frame, width=25, font=("Arial", 11))
        self.name_entry.grid(row=0, column=1, padx=10, pady=10)
        
        # Order Selection
        tk.Label(
            input_frame, 
            text="Select Order:", 
            font=("Arial", 12),
            bg="#f5f5f5"
        ).grid(row=1, column=0, padx=10, pady=10, sticky="w")
        
        self.order_var = tk.StringVar()
        orders = list(self.shop.order_times.keys())
        self.order_menu = ttk.Combobox(
            input_frame, 
            textvariable=self.order_var,
            values=orders,
            width=23,
            font=("Arial", 11),
            state="readonly"
        )
        self.order_menu.grid(row=1, column=1, padx=10, pady=10)
        self.order_menu.set("Select a drink")
        
        # Add to Queue Button
        add_btn = tk.Button(
            input_frame,
            text="➕ Add to Queue",
            command=self.add_to_queue,
            bg="#4CAF50",
            fg="white",
            font=("Arial", 12, "bold"),
            width=20,
            height=2,
            cursor="hand2"
        )
        add_btn.grid(row=2, column=0, columnspan=2, pady=20)
        
        # Queue Display Section
        queue_frame = tk.Frame(self.root, bg="#f5f5f5")
        queue_frame.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)
        
        tk.Label(
            queue_frame,
            text="📋 Current Queue",
            font=("Arial", 14, "bold"),
            bg="#f5f5f5"
        ).pack()
        
        # Queue Text Display with Scrollbar
        text_frame = tk.Frame(queue_frame)
        text_frame.pack(pady=10)
        
        scrollbar = tk.Scrollbar(text_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.queue_text = tk.Text(
            text_frame,
            height=10,
            width=60,
            font=("Courier", 10),
            bg="#ffffff",
            yscrollcommand=scrollbar.set
        )
        self.queue_text.pack(side=tk.LEFT)
        scrollbar.config(command=self.queue_text.yview)
        
        # Control Buttons
        button_frame = tk.Frame(self.root, bg="#f5f5f5")
        button_frame.pack(pady=10)
        
        process_btn = tk.Button(
            button_frame,
            text="✓ Process Next Order",
            command=self.process_order,
            bg="#2196F3",
            fg="white",
            font=("Arial", 11, "bold"),
            width=18,
            cursor="hand2"
        )
        process_btn.grid(row=0, column=0, padx=10)
        
        clear_btn = tk.Button(
            button_frame,
            text="🗑️ Clear Queue",
            command=self.clear_queue,
            bg="#f44336",
            fg="white",
            font=("Arial", 11, "bold"),
            width=18,
            cursor="hand2"
        )
        clear_btn.grid(row=0, column=1, padx=10)
        
        # Statistics Section
        stats_frame = tk.Frame(self.root, bg="#e0e0e0", relief=tk.RAISED, borderwidth=2)
        stats_frame.pack(pady=15, padx=20, fill=tk.X)
        
        self.wait_label = tk.Label(
            stats_frame,
            text="⏱️ Estimated Wait: 0.0 min",
            font=("Arial", 12, "bold"),
            bg="#e0e0e0",
            fg="#d32f2f"
        )
        self.wait_label.pack(pady=5)
        
        self.stats_label = tk.Label(
            stats_frame,
            text="📊 Customers in Queue: 0 | Total Served: 0 | Avg Wait: 0.0 min",
            font=("Arial", 10),
            bg="#e0e0e0"
        )
        self.stats_label.pack(pady=5)
        
    def add_to_queue(self):
        """Add customer to queue"""
        name = self.name_entry.get().strip()
        order = self.order_var.get()
        
        if not name:
            messagebox.showwarning("Input Error", "Please enter customer name!")
            return
        
        if order == "Select a drink" or not order:
            messagebox.showwarning("Input Error", "Please select an order!")
            return
        
        # Add to queue
        wait_time = self.shop.add_customer(name, order)
        
        # Clear inputs
        self.name_entry.delete(0, tk.END)
        self.order_menu.set("Select a drink")
        
        # Update display
        self.update_display()
        
        # Show confirmation
        messagebox.showinfo(
            "Order Added",
            f"✓ {name}'s {order} added to queue!\n\nEstimated wait: {wait_time} minutes"
        )
    
    def process_order(self):
        """Process the next order in queue"""
        processed = self.shop.process_order()
        
        if processed:
            self.update_display()
            messagebox.showinfo(
                "Order Ready!",
                f"✓ {processed['name']}'s {processed['order']} is ready!\n\n"
                f"Processing time: {processed['actual_time']} minutes"
            )
        else:
            messagebox.showinfo("Queue Empty", "No orders in queue to process!")
    
    def clear_queue(self):
        """Clear all orders from queue"""
        if self.shop.queue:
            confirm = messagebox.askyesno(
                "Confirm Clear",
                "Are you sure you want to clear all orders from the queue?"
            )
            if confirm:
                self.shop.queue.clear()
                self.update_display()
                messagebox.showinfo("Queue Cleared", "All orders removed from queue!")
        else:
            messagebox.showinfo("Queue Empty", "Queue is already empty!")
    
    def update_display(self):
        """Update all display elements"""
        # Clear queue text
        self.queue_text.delete(1.0, tk.END)
        
        # Display queue
        queue_info = self.shop.get_queue_info()
        if queue_info:
            self.queue_text.insert(tk.END, f"{'Pos':<5} {'Name':<20} {'Order':<15} {'Est. Time':<10}\n")
            self.queue_text.insert(tk.END, "=" * 60 + "\n")
            
            for i, customer in enumerate(queue_info, 1):
                line = f"{i:<5} {customer['name']:<20} {customer['order']:<15} {customer['estimated_time']} min\n"
                self.queue_text.insert(tk.END, line)
        else:
            self.queue_text.insert(tk.END, "\n\n          No customers in queue.\n          Add orders to get started!")
        
        # Update wait time
        wait_time = self.shop.predict_wait_time()
        self.wait_label.config(text=f"⏱️ Estimated Wait: {wait_time} min")
        
        # Update statistics
        stats = self.shop.get_statistics()
        self.stats_label.config(
            text=f"📊 Customers in Queue: {stats['current_queue']} | "
                 f"Total Served: {stats['total_served']} | "
                 f"Avg Wait: {stats['avg_wait_time']} min"
        )


def main():
    """Main function to run the application"""
    root = tk.Tk()
    app = CoffeeShopGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
