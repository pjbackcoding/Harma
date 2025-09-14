import keyboard
import pyautogui
import pyperclip
import tkinter as tk
from tkinter import messagebox, scrolledtext, ttk, simpledialog
import threading
import time
import os
import json
from openai import OpenAI
import sys
import logging
import psutil
import signal

# Configure logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s',
    handlers=[
        logging.FileHandler('text_selector.log'),
        logging.StreamHandler()
    ]
)

class TextSelectorApp:
    def __init__(self):
        self.client = None
        self.config_file = "config.json"
        self.instructions_file = "instructions.json"
        self.load_config()
        self.load_instructions()
        self.setup_openai()
        self.popup_window = None
        self.shutdown_timer = None
        self.start_time = time.time()
        
    def load_config(self):
        """Load configuration from file or create default config"""
        default_config = {
            "openai_api_key": "",
            "model": "gpt-3.5-turbo",
            "prompt_template": "Please analyze and explain the following text:\n\n{text}"
        }
        
        try:
            logging.debug(f"Current working directory: {os.getcwd()}")
            logging.debug(f"Looking for config file: {self.config_file}")
            logging.debug(f"Config file exists: {os.path.exists(self.config_file)}")
            
            if os.path.exists(self.config_file):
                logging.debug(f"Loading config from: {os.path.abspath(self.config_file)}")
                with open(self.config_file, 'r') as f:
                    self.config = json.load(f)
                logging.debug(f"Config loaded: {list(self.config.keys())}")
                logging.debug(f"API key in config: {'Yes' if self.config.get('openai_api_key') else 'No'}")
            else:
                logging.debug("Config file not found, creating default")
                self.config = default_config
                self.save_config()
        except Exception as e:
            logging.error(f"Error loading config: {e}")
            self.config = default_config
    
    def save_config(self):
        """Save configuration to file"""
        try:
            with open(self.config_file, 'w') as f:
                json.dump(self.config, f, indent=2)
        except Exception as e:
            logging.error(f"Error saving config: {e}")
    
    def save_instructions(self):
        """Save instructions to file"""
        try:
            with open(self.instructions_file, 'w') as f:
                json.dump(self.instructions, f, indent=2)
            logging.debug("Instructions saved successfully")
        except Exception as e:
            logging.error(f"Error saving instructions: {e}")
    
    def load_instructions(self):
        """Load presaved instructions from file"""
        try:
            if os.path.exists(self.instructions_file):
                with open(self.instructions_file, 'r') as f:
                    self.instructions = json.load(f)
                logging.debug(f"Loaded {len(self.instructions.get('instructions', []))} presaved instructions")
            else:
                self.instructions = {"instructions": []}
                logging.debug("No instructions file found, using empty list")
        except Exception as e:
            logging.error(f"Error loading instructions: {e}")
            self.instructions = {"instructions": []}
    
    def setup_openai(self):
        """Initialize OpenAI client with correct API format"""
        # Always use environment variable first
        api_key = os.getenv("OPENAI_API_KEY")
        logging.debug(f"Environment API key: {'Found' if api_key else 'Not found'}")
        
        if not api_key:
            # Fallback to config file
            api_key = self.config.get("openai_api_key")
            logging.debug(f"Config API key: {'Found' if api_key else 'Not found'}")
        
        if api_key:
            try:
                logging.debug(f"API key length: {len(api_key)} characters")
                
                # Create OpenAI client - this is the correct format for OpenAI 1.x
                self.client = OpenAI(api_key=api_key)
                logging.info("OpenAI client initialized successfully")
                
                # Test the client
                try:
                    response = self.client.chat.completions.create(
                        model=self.config.get("model", "gpt-4o"),
                        messages=[{"role": "user", "content": "Hello"}],
                        max_tokens=5
                    )
                    logging.info("OpenAI API test successful")
                except Exception as test_e:
                    logging.error(f"OpenAI API test failed: {test_e}")
                    
            except Exception as e:
                logging.error(f"Error initializing OpenAI client: {e}")
                logging.error(f"Exception type: {type(e).__name__}")
                logging.error(f"Exception message: {str(e)}")
                self.client = None
        else:
            logging.warning("No OpenAI API key found in environment or config")
            self.client = None
    
    def get_selected_text(self):
        """Get currently selected text from clipboard"""
        try:
            # Save current clipboard content
            original_clipboard = pyperclip.paste()
            
            # Disable pyautogui pause to prevent interruption
            pyautogui.PAUSE = 0.01
            
            # Copy selected text
            pyautogui.hotkey('ctrl', 'c')
            time.sleep(0.05)  # Wait for clipboard to update
            
            selected_text = pyperclip.paste()
            
            # Reset pause
            pyautogui.PAUSE = 0.1
            
            # If no text was selected, return empty string
            if selected_text == original_clipboard:
                return ""
            
            return selected_text
        except KeyboardInterrupt:
            logging.info("Text selection interrupted by user")
            return ""
        except Exception as e:
            logging.error(f"Error getting selected text: {e}")
            return ""
    
    def get_full_page_text(self):
        """Get all text from the current page"""
        try:
            # Save current clipboard content
            original_clipboard = pyperclip.paste()
            
            # Disable pyautogui pause to prevent interruption
            pyautogui.PAUSE = 0.01
            
            # Select all text
            pyautogui.hotkey('ctrl', 'a')
            time.sleep(0.05)
            
            # Copy all text
            pyautogui.hotkey('ctrl', 'c')
            time.sleep(0.05)
            
            full_text = pyperclip.paste()
            
            # Reset pause
            pyautogui.PAUSE = 0.1
            
            # Restore original clipboard if different
            if full_text != original_clipboard:
                # Keep the new text, don't restore
                pass
            
            return full_text
        except KeyboardInterrupt:
            logging.info("Text capture interrupted by user")
            return ""
        except Exception as e:
            logging.error(f"Error getting full page text: {e}")
            return ""
    
    def create_popup(self):
        """Create the main popup window"""
        if self.popup_window and self.popup_window.winfo_exists():
            self.popup_window.lift()
            return
        
        self.popup_window = tk.Toplevel()
        self.popup_window.title("Text Selector & AI Assistant")
        self.popup_window.geometry("800x600")
        self.popup_window.attributes('-topmost', True)
        
        # Main frame
        main_frame = ttk.Frame(self.popup_window, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.popup_window.columnconfigure(0, weight=1)
        self.popup_window.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(2, weight=1)
        main_frame.rowconfigure(6, weight=1)
        
        # Text selection buttons
        ttk.Label(main_frame, text="Select Text:", font=('Arial', 12, 'bold')).grid(row=0, column=0, columnspan=2, sticky=tk.W, pady=(0, 10))
        
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        ttk.Button(button_frame, text="Get Selected Text", command=self.load_selected_text).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="Get Full Page", command=self.load_full_page_text).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="Clear Text", command=self.clear_text).pack(side=tk.LEFT)
        
        # Text display area
        ttk.Label(main_frame, text="Captured Text:", font=('Arial', 10, 'bold')).grid(row=2, column=0, sticky=(tk.W, tk.N), pady=(0, 5))
        
        self.text_display = scrolledtext.ScrolledText(main_frame, height=8, wrap=tk.WORD)
        self.text_display.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        
        # Presaved instructions section
        instructions_frame = ttk.LabelFrame(main_frame, text="Presaved Instructions", padding="5")
        instructions_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        instructions_frame.columnconfigure(1, weight=1)
        instructions_frame.columnconfigure(2, weight=0)
        instructions_frame.columnconfigure(3, weight=0)
        
        ttk.Label(instructions_frame, text="Select:").grid(row=0, column=0, sticky=tk.W, padx=(0, 5))
        
        self.instruction_var = tk.StringVar(value="")
        self.instruction_combo = ttk.Combobox(instructions_frame, textvariable=self.instruction_var, state="readonly")
        self.instruction_combo.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(0, 5))
        self.instruction_combo.bind('<<ComboboxSelected>>', self.on_instruction_selected)
        
        ttk.Button(instructions_frame, text="Use Selected", command=self.use_selected_instruction).grid(row=0, column=2, padx=(5, 0))
        ttk.Button(instructions_frame, text="Manage", command=self.manage_instructions).grid(row=0, column=3, padx=(5, 0))
        
        # Populate the combo box
        self.update_instruction_combo()
        
        # Additional input area
        ttk.Label(main_frame, text="Additional Instructions (optional):", font=('Arial', 10, 'bold')).grid(row=4, column=0, sticky=tk.W, pady=(0, 5))
        
        self.additional_input = scrolledtext.ScrolledText(main_frame, height=3, wrap=tk.WORD)
        self.additional_input.grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Send to ChatGPT button
        send_frame = ttk.Frame(main_frame)
        send_frame.grid(row=5, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        ttk.Button(send_frame, text="Send to ChatGPT", command=self.send_to_chatgpt, style='Accent.TButton').pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(send_frame, text="Configure API Key", command=self.configure_api_key).pack(side=tk.LEFT)
        
        # Response area
        ttk.Label(main_frame, text="ChatGPT Response:", font=('Arial', 10, 'bold')).grid(row=6, column=0, sticky=tk.W, pady=(0, 5))
        
        self.response_display = scrolledtext.ScrolledText(main_frame, height=10, wrap=tk.WORD, state=tk.DISABLED)
        self.response_display.grid(row=6, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Status bar
        self.status_var = tk.StringVar()
        self.status_var.set("Ready")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.grid(row=7, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 0))
        
        # Bind close event
        self.popup_window.protocol("WM_DELETE_WINDOW", self.close_popup)
    
    def update_instruction_combo(self):
        """Update the instruction combo box with available instructions"""
        instruction_titles = [""] + [instr["title"] for instr in self.instructions.get("instructions", [])]
        self.instruction_combo['values'] = instruction_titles
    
    def on_instruction_selected(self, event=None):
        """Handle instruction selection from combo box"""
        selected_title = self.instruction_var.get()
        if selected_title:
            self.status_var.set(f"Selected: {selected_title}")
        else:
            self.status_var.set("Ready")
    
    def use_selected_instruction(self):
        """Use the selected instruction as additional instructions"""
        selected_title = self.instruction_var.get()
        if not selected_title:
            messagebox.showwarning("No Selection", "Please select an instruction first.")
            return
        
        # Find the selected instruction
        for instr in self.instructions.get("instructions", []):
            if instr["title"] == selected_title:
                # Clear additional input and add the instruction prompt
                self.additional_input.delete(1.0, tk.END)
                self.additional_input.insert(1.0, instr["prompt"].replace("{text}", "[Selected Text]"))
                self.status_var.set(f"Applied instruction: {selected_title}")
                break
    
    def manage_instructions(self):
        """Open instruction management window"""
        manage_window = tk.Toplevel(self.popup_window)
        manage_window.title("Manage Instructions")
        manage_window.geometry("700x500")
        manage_window.attributes('-topmost', True)
        
        # Main frame
        main_frame = ttk.Frame(manage_window, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Title
        ttk.Label(main_frame, text="Instruction Management", font=('Arial', 14, 'bold')).pack(pady=(0, 10))
        
        # Instructions list
        list_frame = ttk.LabelFrame(main_frame, text="Existing Instructions", padding="5")
        list_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Create listbox with scrollbar
        list_container = ttk.Frame(list_frame)
        list_container.pack(fill=tk.BOTH, expand=True)
        
        scrollbar = ttk.Scrollbar(list_container)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.instruction_listbox = tk.Listbox(list_container, yscrollcommand=scrollbar.set)
        self.instruction_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.instruction_listbox.yview)
        
        self.refresh_instruction_list()
        
        # Buttons frame
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Button(button_frame, text="Add New", command=lambda: self.add_edit_instruction(manage_window)).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(button_frame, text="Edit Selected", command=lambda: self.edit_selected_instruction(manage_window)).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(button_frame, text="Delete Selected", command=self.delete_selected_instruction).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(button_frame, text="Close", command=manage_window.destroy).pack(side=tk.RIGHT)
    
    def refresh_instruction_list(self):
        """Refresh the instruction listbox"""
        self.instruction_listbox.delete(0, tk.END)
        for instr in self.instructions.get("instructions", []):
            display_text = f"{instr['title']} - {instr.get('description', 'No description')}"
            self.instruction_listbox.insert(tk.END, display_text)
    
    def add_edit_instruction(self, parent_window, instruction=None, index=None):
        """Add or edit an instruction"""
        edit_window = tk.Toplevel(parent_window)
        edit_window.title("Add/Edit Instruction")
        edit_window.geometry("600x500")
        edit_window.attributes('-topmost', True)
        
        # Main frame
        main_frame = ttk.Frame(edit_window, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Title
        title_text = "Edit Instruction" if instruction else "Add New Instruction"
        ttk.Label(main_frame, text=title_text, font=('Arial', 12, 'bold')).pack(pady=(0, 15))
        
        # Form fields
        # Title field
        ttk.Label(main_frame, text="Title:").pack(anchor=tk.W)
        title_entry = ttk.Entry(main_frame, width=60)
        title_entry.pack(fill=tk.X, pady=(0, 10))
        
        # Description field
        ttk.Label(main_frame, text="Description:").pack(anchor=tk.W)
        desc_entry = ttk.Entry(main_frame, width=60)
        desc_entry.pack(fill=tk.X, pady=(0, 10))
        
        # Prompt field
        ttk.Label(main_frame, text="Prompt Template (use {text} as placeholder):").pack(anchor=tk.W)
        prompt_frame = ttk.Frame(main_frame)
        prompt_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
        
        prompt_scrollbar = ttk.Scrollbar(prompt_frame)
        prompt_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        prompt_text = tk.Text(prompt_frame, height=12, wrap=tk.WORD, yscrollcommand=prompt_scrollbar.set)
        prompt_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        prompt_scrollbar.config(command=prompt_text.yview)
        
        # Pre-fill if editing
        if instruction:
            title_entry.insert(0, instruction.get("title", ""))
            desc_entry.insert(0, instruction.get("description", ""))
            prompt_text.insert("1.0", instruction.get("prompt", ""))
        
        def save_instruction():
            title = title_entry.get().strip()
            description = desc_entry.get().strip()
            prompt = prompt_text.get("1.0", tk.END).strip()
            
            if not title:
                messagebox.showerror("Error", "Title is required!")
                return
            
            if not prompt:
                messagebox.showerror("Error", "Prompt is required!")
                return
            
            if "{text}" not in prompt:
                result = messagebox.askyesno("Warning", 
                    "Prompt doesn't contain {text} placeholder. This means the selected text won't be included. Continue anyway?")
                if not result:
                    return
            
            # Create instruction object
            new_instruction = {
                "id": instruction.get("id", f"custom_{int(time.time())}") if instruction else f"custom_{int(time.time())}",
                "title": title,
                "description": description,
                "prompt": prompt
            }
            
            instructions_list = self.instructions.get("instructions", [])
            
            if instruction and index is not None:
                # Edit existing
                instructions_list[index] = new_instruction
            else:
                # Add new
                instructions_list.append(new_instruction)
            
            self.instructions["instructions"] = instructions_list
            self.save_instructions()
            self.update_instruction_combo()
            self.refresh_instruction_list()
            
            messagebox.showinfo("Success", "Instruction saved successfully!")
            edit_window.destroy()
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X)
        
        ttk.Button(button_frame, text="Save", command=save_instruction).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(button_frame, text="Cancel", command=edit_window.destroy).pack(side=tk.LEFT)
    
    def edit_selected_instruction(self, parent_window):
        """Edit the selected instruction"""
        selection = self.instruction_listbox.curselection()
        if not selection:
            messagebox.showwarning("Warning", "Please select an instruction to edit!")
            return
        
        index = selection[0]
        instructions_list = self.instructions.get("instructions", [])
        if index < len(instructions_list):
            instruction = instructions_list[index]
            self.add_edit_instruction(parent_window, instruction, index)
    
    def delete_selected_instruction(self):
        """Delete the selected instruction"""
        selection = self.instruction_listbox.curselection()
        if not selection:
            messagebox.showwarning("Warning", "Please select an instruction to delete!")
            return
        
        index = selection[0]
        instructions_list = self.instructions.get("instructions", [])
        if index < len(instructions_list):
            instruction = instructions_list[index]
            result = messagebox.askyesno("Confirm Delete", 
                f"Are you sure you want to delete '{instruction['title']}'?")
            
            if result:
                del instructions_list[index]
                self.instructions["instructions"] = instructions_list
                self.save_instructions()
                self.update_instruction_combo()
                self.refresh_instruction_list()
                messagebox.showinfo("Success", "Instruction deleted successfully!")
    
    def load_selected_text(self):
        """Load currently selected text into the display"""
        self.status_var.set("Getting selected text...")
        self.popup_window.update()
        
        # Hide window temporarily to get text from background
        self.popup_window.withdraw()
        time.sleep(0.1)
        
        selected_text = self.get_selected_text()
        
        # Show window again
        self.popup_window.deiconify()
        
        if selected_text:
            self.text_display.delete(1.0, tk.END)
            self.text_display.insert(1.0, selected_text)
            self.status_var.set(f"Loaded {len(selected_text)} characters of selected text")
        else:
            self.status_var.set("No text selected or unable to get selected text")
    
    def load_full_page_text(self):
        """Load full page text into the display"""
        self.status_var.set("Getting full page text...")
        self.popup_window.update()
        
        # Hide window temporarily to get text from background
        self.popup_window.withdraw()
        time.sleep(0.1)
        
        full_text = self.get_full_page_text()
        
        # Show window again
        self.popup_window.deiconify()
        
        if full_text:
            self.text_display.delete(1.0, tk.END)
            self.text_display.insert(1.0, full_text)
            self.status_var.set(f"Loaded {len(full_text)} characters of full page text")
        else:
            self.status_var.set("Unable to get full page text")
    
    def clear_text(self):
        """Clear the text display"""
        self.text_display.delete(1.0, tk.END)
        self.status_var.set("Text cleared")
    
    def configure_api_key(self):
        """Configure OpenAI API key"""
        api_key = simpledialog.askstring(
            "OpenAI API Key", 
            "Enter your OpenAI API key:",
            show='*',
            parent=self.popup_window
        )
        
        if api_key:
            self.config["openai_api_key"] = api_key
            self.save_config()
            self.setup_openai()
            self.status_var.set("API key configured successfully")
        else:
            self.status_var.set("API key configuration cancelled")
    
    def send_to_chatgpt(self):
        """Send text to ChatGPT and display response"""
        logging.debug("send_to_chatgpt called")
        logging.debug(f"Client status: {'Initialized' if self.client else 'Not initialized'}")
        
        if not self.client:
            error_msg = "OpenAI API key not configured. Please configure it first."
            logging.error(error_msg)
            messagebox.showerror("Error", error_msg)
            return
        
        text_content = self.text_display.get(1.0, tk.END).strip()
        logging.debug(f"Text content length: {len(text_content)}")
        
        if not text_content:
            warning_msg = "No text to send. Please select or load some text first."
            logging.warning(warning_msg)
            messagebox.showwarning("Warning", warning_msg)
            return
        
        additional_instructions = self.additional_input.get(1.0, tk.END).strip()
        logging.debug(f"Additional instructions: {additional_instructions[:50] if additional_instructions else 'None'}")
        
        # Prepare the prompt
        if additional_instructions:
            # Check if it's a presaved instruction template that needs text substitution
            if "{text}" in additional_instructions:
                prompt = additional_instructions.replace("{text}", text_content)
            else:
                prompt = f"{additional_instructions}\n\nText to analyze:\n{text_content}"
        else:
            prompt = self.config["prompt_template"].format(text=text_content)
        
        logging.debug(f"Final prompt length: {len(prompt)}")
        logging.debug(f"Using model: {self.config['model']}")
        
        self.status_var.set("Sending to ChatGPT...")
        self.popup_window.update()
        
        # Send request in a separate thread to avoid blocking UI
        logging.debug("Starting request thread")
        threading.Thread(target=self._send_request_thread, args=(prompt,), daemon=True).start()
    
    def _send_request_thread(self, prompt):
        """Send request to OpenAI in a separate thread"""
        logging.debug("Request thread started")
        try:
            logging.debug(f"Making API call with model: {self.config['model']}")
            logging.debug(f"Prompt preview: {prompt[:100]}...")
            
            response = self.client.chat.completions.create(
                model=self.config["model"],
                messages=[
                    {"role": "user", "content": prompt}
                ],
                max_tokens=2000,
                temperature=0.7
            )
            
            logging.debug("API call successful")
            response_text = response.choices[0].message.content
            logging.debug(f"Response length: {len(response_text)} characters")
            
            # Update UI in main thread
            self.popup_window.after(0, self._update_response, response_text)
            
        except Exception as e:
            error_msg = f"Error communicating with OpenAI: {str(e)}"
            logging.error(f"API call failed: {error_msg}")
            logging.debug(f"Exception type: {type(e).__name__}")
            logging.debug(f"Exception details: {str(e)}")
            self.popup_window.after(0, self._update_response, f"ERROR: {error_msg}")
    
    def _update_response(self, response_text):
        """Update the response display with ChatGPT response"""
        self.response_display.config(state=tk.NORMAL)
        self.response_display.delete(1.0, tk.END)
        self.response_display.insert(1.0, response_text)
        self.response_display.config(state=tk.DISABLED)
        self.status_var.set("Response received from ChatGPT")
    
    def close_popup(self):
        """Close the popup window"""
        if self.popup_window:
            self.popup_window.destroy()
            self.popup_window = None
    
    def on_hotkey_pressed(self):
        """Handle hotkey press event"""
        logging.info("Hotkey pressed")
        try:
            # Schedule the popup creation in the main thread
            if hasattr(self, 'root') and self.root:
                self.root.after(0, self._create_popup_safe)
            else:
                # If no root window exists, create one
                threading.Thread(target=self._handle_hotkey_thread, daemon=True).start()
        except Exception as e:
            logging.error(f"Error handling hotkey: {e}")
    
    def _create_popup_safe(self):
        """Safely create popup in main thread"""
        try:
            if self.popup_window and self.popup_window.winfo_exists():
                # If popup exists, bring it to front
                self.popup_window.lift()
                self.popup_window.attributes('-topmost', True)
            else:
                # Create new popup
                self.create_popup()
        except Exception as e:
            logging.error(f"Error creating popup: {e}")
    
    def _handle_hotkey_thread(self):
        """Handle hotkey in separate thread when no main loop exists"""
        try:
            # Create a temporary root for the popup
            temp_root = tk.Tk()
            temp_root.withdraw()
            self.root = temp_root
            self._create_popup_safe()
            temp_root.mainloop()
        except Exception as e:
            logging.error(f"Error in hotkey thread: {e}")
    
    def start_background_service(self):
        """Start the background service with hotkey listener"""
        logging.info("Starting Text Selector background service...")
        
        try:
            # Try multiple hotkey combinations for better compatibility
            hotkey_combinations = [
                'ctrl+shift+q',  # More reliable fallback
                '²+²',           # Original request
                'alt+²',         # Alternative
            ]
            
            for hotkey in hotkey_combinations:
                try:
                    keyboard.add_hotkey(hotkey, self.on_hotkey_pressed)
                    logging.info(f"Hotkey {hotkey} registered successfully")
                except Exception as e:
                    logging.warning(f"Failed to register hotkey {hotkey}: {e}")
            
            # Show a test popup to confirm the service is running
            root = tk.Tk()
            root.withdraw()
            messagebox.showinfo("Service Started", 
                              "Text Selector service is running!\n\n" +
                              "Hotkeys:\n" +
                              "• Ctrl+Shift+Q (recommended)\n" +
                              "• ²² (if supported)\n" +
                              "• Alt+²")
            
            # Keep the service running
            keyboard.wait()
            
        except Exception as e:
            logging.error(f"Error in background service: {e}")
            messagebox.showerror("Error", f"Failed to start background service: {e}")
    
    def kill_all_instances(self):
        """Kill all instances of this process"""
        try:
            current_process = psutil.Process()
            process_name = current_process.name()
            current_pid = current_process.pid
            
            logging.info(f"Killing all instances of {process_name} (current PID: {current_pid})")
            
            # Find all processes with the same name
            killed_count = 0
            for proc in psutil.process_iter(['pid', 'name']):
                try:
                    if proc.info['name'] == process_name or 'python' in proc.info['name'].lower():
                        # Check if it's running our script
                        try:
                            cmdline = proc.cmdline()
                            if any('text_selector.py' in arg for arg in cmdline):
                                proc.terminate()
                                killed_count += 1
                                logging.info(f"Terminated process PID: {proc.info['pid']}")
                        except (psutil.NoSuchProcess, psutil.AccessDenied):
                            continue
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            
            # Force kill after 3 seconds if processes are still running
            time.sleep(3)
            for proc in psutil.process_iter(['pid', 'name']):
                try:
                    if proc.info['name'] == process_name or 'python' in proc.info['name'].lower():
                        try:
                            cmdline = proc.cmdline()
                            if any('text_selector.py' in arg for arg in cmdline):
                                proc.kill()
                                logging.info(f"Force killed process PID: {proc.info['pid']}")
                        except (psutil.NoSuchProcess, psutil.AccessDenied):
                            continue
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            
            logging.info(f"Auto-shutdown completed. Killed {killed_count} processes.")
            
        except Exception as e:
            logging.error(f"Error during auto-shutdown: {e}")
        finally:
            # Exit the current process
            os._exit(0)
    
    def start_shutdown_timer(self):
        """Start the 1-minute shutdown timer"""
        def shutdown_after_delay():
            time.sleep(60)  # Wait for 1 minute (60 seconds)
            logging.info("Auto-shutdown timer triggered after 1 minute")
            self.kill_all_instances()
        
        self.shutdown_timer = threading.Thread(target=shutdown_after_delay, daemon=True)
        self.shutdown_timer.start()
        logging.info("Auto-shutdown timer started - will terminate all instances in 1 minute")

def main():
    """Main function to start the application"""
    try:
        app = TextSelectorApp()
        
        # Create a hidden root window for the service
        root = tk.Tk()
        root.withdraw()
        app.root = root
        
        # Start the auto-shutdown timer
        app.start_shutdown_timer()
        
        # Start the background service in a separate thread
        service_thread = threading.Thread(target=app.start_background_service, daemon=True)
        service_thread.start()
        
        # Run the main GUI loop
        root.mainloop()
        
    except KeyboardInterrupt:
        logging.info("Service stopped by user")
    except Exception as e:
        logging.error(f"Unexpected error: {e}")
        messagebox.showerror("Error", f"Unexpected error: {e}")

if __name__ == "__main__":
    main()
