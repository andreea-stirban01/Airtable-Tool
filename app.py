import customtkinter as ctk
import tkinter as tk
import pandas as pd
from tkinter import Listbox
from tkinter import messagebox
from openpyxl import load_workbook
from airtable import AirtableAutomation
from documents import DocumentFinder

from variables import (
    COUNTRIES,
    EMPLOYMENT_TYPE,
    PAYROLL_FILE
)
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

class AirtableImporterGUI:

    def __init__(self):
        self.root = ctk.CTk()
        self.root.title("Airtable Form")
        self.root.geometry("900x750")
        self.root.resizable(False, False)

        self.df = None
        self.employee_names = []
        self.gender_var = tk.StringVar(
            value="Male"
        )
        self.country_var = tk.StringVar(
            value="Finland"
        )
       
        self.selected_employee = None
        self.selected_row = None
        self.selected_index = None
        self.airtable = None
        self.employee_lookup = {}

        self.document_finder = DocumentFinder()

        self.build_gui()

        self.load_payroll_file()

    def build_gui(self):

        # TITLE
        title = ctk.CTkLabel(
            self.root,
            text="Airtable Form",
            font=("Segoe UI", 24, "bold")
        )
        title.pack(pady=15)

        config_frame = ctk.CTkFrame(self.root)
        config_frame.pack(
            fill="x",
            padx=20,
            pady=10
        )

        ctk.CTkLabel(
            config_frame,
            text="Country:"
        ).grid(
            row=0,
            column=0,
            padx=10,
            pady=10
        )

        self.country_dropdown = ctk.CTkOptionMenu(
            config_frame,
            variable=self.country_var,
            values=COUNTRIES,
            width=180
        )

        self.country_dropdown.grid(
            row=0,
            column=1,
            padx=10
        )

        
        # SEARCH
        search_frame = ctk.CTkFrame(self.root)
        search_frame.pack(fill="x", padx=20, pady=5)

        ctk.CTkLabel(
            search_frame,
            text="Search Employee:"
        ).pack(anchor="w", padx=10, pady=(10, 5))

        self.search_entry = ctk.CTkEntry(
            search_frame,
            placeholder_text="Search employee..."
        )
        self.search_entry.pack(fill="x", padx=10, pady=(0, 10))
        self.search_entry.bind(
            "<KeyRelease>",
            self.filter_employees
        )

        # RESULTS
        results_frame = ctk.CTkFrame(self.root)
        results_frame.pack(fill="x", padx=20, pady=5)

        ctk.CTkLabel(
            results_frame,
            text="Employees Pending Submission:"
        ).pack(anchor="w", padx=10, pady=(10, 5))

        
        self.results_listbox = Listbox(
            results_frame,
            height=8,
            font=("Segoe UI", 11)
        )

        self.results_listbox.pack(
            fill="x",
            padx=10,
            pady=(0, 10)
        )

        self.results_listbox.bind(
            "<<ListboxSelect>>",
            self.select_employee
        )

        # SELECTED EMPLOYEE
        selected_frame = ctk.CTkFrame(self.root)
        selected_frame.pack(fill="x", padx=20, pady=5)

        ctk.CTkLabel(
            selected_frame,
            text="Selected Employee:"
        ).pack(anchor="w", padx=10, pady=(10, 0))

        self.selected_label = ctk.CTkLabel(
            selected_frame,
            text="No employee selected"
        )
        self.selected_label.pack(anchor="w", padx=10, pady=(0, 10))

        # GENDER

        gender_frame = ctk.CTkFrame(self.root)
        gender_frame.pack(fill="x", padx=20, pady=5)

        ctk.CTkLabel(
            gender_frame,
            text="Gender:"
        ).pack(side="left", padx=10, pady=10)

        male_radio = ctk.CTkRadioButton(
            gender_frame,
            text="Male",
            variable=self.gender_var,
            value="Male"
        )

        male_radio.pack(side="left", padx=10)

        female_radio = ctk.CTkRadioButton(
            gender_frame,
            text="Female",
            variable=self.gender_var,
            value="Female"
        )

        female_radio.pack(side="left", padx=10)

        # ACTIONS
        actions_frame = ctk.CTkFrame(self.root)
        actions_frame.pack(fill="x", padx=20, pady=5)

        buttons_row = ctk.CTkFrame(
            actions_frame,
            fg_color="transparent"
        )
        buttons_row.pack(pady=15)

        self.open_btn = ctk.CTkButton(
            buttons_row,
            text="Open Form",
            width=180,
            command=self.open_airtable
        )
        self.open_btn.pack(side="left", padx=5)

        self.submit_btn = ctk.CTkButton(
            buttons_row,
            text="Complete & Submit",
            width=180,
            command=self.fill_submit
        )
        self.submit_btn.pack(side="left", padx=5)

        # STATUS
        status_frame = ctk.CTkFrame(self.root)
        status_frame.pack(fill="x", padx=20, pady=5)

        ctk.CTkLabel(
            status_frame,
            text="Status:"
        ).pack(anchor="w", padx=10, pady=(10, 0))

        self.status_label = ctk.CTkLabel(
            status_frame,
            text="Ready"
        )
        self.status_label.pack(anchor="w", padx=10, pady=(0, 10))

    def fill_only(self):

        if self.selected_row is None:

            messagebox.showwarning(
                "No Employee Selected",
                "Please select an employee."
            )

            return

        if self.airtable is None:

            messagebox.showwarning(
                "Warning",
                "Please open Airtable first."
            )
            return

        self.airtable.fill_first_last_name(
            str(self.selected_row["Name"]),
            str(self.selected_row["Surname"])
            
        )
        self.airtable.select_gender(
            self.gender_var.get()
        )
        self.airtable.fill_date_of_birth(
            self.selected_row["DoB"]
        )
        self.airtable.fill_start_date(
            self.selected_row["Start Date"]
        )

        self.airtable.select_country(
            self.country_var.get()
        )

        project = str(
            self.selected_row["Site"]
        ).upper().replace(" ", "")

        project = (
            project
            .replace("HEL10/11", "HEL10")
            .replace("HEL16/17", "HEL 16")
            .replace("HEL17/18", "HEL 17")
            .replace("HEL04/05", "HEL 04")
            .replace("VAA01/02", "VASXX01")
        )

        self.airtable.select_project(project)

        job_title = str(
            self.selected_row["Tax Form Job Title"]
        ).strip()

        job_title = (
            job_title
            .replace(
                "H&S Administrator",
                "Health and Safety Administrator"
            )
            .replace(
                "Project Engineer",
                "Engineer"
            )
        )
        self.airtable.select_job_title(
            job_title
        )

        # self.airtable.select_employment_type(
        #     EMPLOYMENT_TYPE
        # )
        file_path = self.document_finder.find_gov_id(
            self.selected_row["Name"],
            self.selected_row["Surname"]
        )

        if file_path:

            print(file_path)

            self.airtable.upload_gov_id(
                file_path[0]
            )

        else:

            messagebox.showinfo(
                "GOV ID",
                f"No GOV ID document found for "
                f"{self.selected_row['Name']} "
                f"{self.selected_row['Surname']}.\n\n"
                f"Please upload the document manually."
            )

    def update_results(self, employees):

        self.results_listbox.delete(0, "end")

        for employee in employees:
            self.results_listbox.insert("end", employee)


    def filter_employees(self, event=None):

        search_text = self.search_entry.get().lower()

        filtered = []

        for employee in self.employee_names:

            if search_text in employee.lower():
                filtered.append(employee)

        self.update_results(filtered)


    def select_employee(self, event=None):

        selection = self.results_listbox.curselection()

        if not selection:
            return

        employee = self.results_listbox.get(selection[0])

        self.selected_employee = employee

        row_index = self.employee_lookup[employee]

        self.selected_row = self.df.loc[row_index]
        self.selected_index = row_index

        site = str(self.selected_row["Site"])
        job = str(self.selected_row["Tax Form Job Title"])

        self.selected_label.configure(
            text=f"{employee}\nSite: {site}\nJob: {job}"
        )

        self.status_label.configure(
            text=f"Selected: {employee}"
        )

 

    def open_airtable(self):

        if self.airtable is not None:

            try:

                self.status_label.configure(
                    text="Airtable already open"
                )

                return

            except:

                self.airtable = None

        try:

            self.airtable = AirtableAutomation()

            self.airtable.open_form()

            self.status_label.configure(
                text="Airtable opened"
            )

        except Exception as e:

            import traceback

            traceback.print_exc()

            messagebox.showerror(
                "Open Airtable Error",
                str(e)
            )

    def load_payroll_file(self):

        try:

            self.df = pd.read_excel(
                PAYROLL_FILE,
                engine="openpyxl"
            )

            if not PAYROLL_FILE.exists():

                messagebox.showerror(
                    "Payroll File Not Found",
                    f"File not found:\n\n{PAYROLL_FILE}"
                )

                return

            self.employee_names = []
            self.employee_lookup = {}

            for _, row in self.df.iterrows():

                airtable_status = str(
                    row["Airtable Form"]
                ).strip().upper()

                if airtable_status != "PENDING":
                    continue

                first_name = str(
                    row["Name"]
                ).strip()

                last_name = str(
                    row["Surname"]
                ).strip()

                full_name = f"{first_name} {last_name}"

                self.employee_names.append(full_name)

                self.employee_lookup[full_name] = row.name

            self.update_results(
                self.employee_names
            )

        except Exception as e:

            print(e)

    def mark_as_completed(self):

        if self.selected_index is None:
            print("NO INDEX")
            return
        wb = load_workbook(PAYROLL_FILE)
        ws = wb["Finland Payroll"]
        airtable_col = None

        for row in ws.iter_rows(min_row=1, max_row=1):

            for cell in row:

                if (
                    cell.value is not None
                    and str(cell.value).strip() == "Airtable Form"
                ):

                    airtable_col = cell.column

                    print(
                        "FOUND COLUMN =",
                        airtable_col
                    )

                    break

        if airtable_col is None:

            print("Airtable Form column not found")
            return

        excel_row = self.selected_index + 2
        ws.cell(
            row=excel_row,
            column=airtable_col
        ).value = "Submitted"

        wb.save(PAYROLL_FILE)

        self.status_label.configure(
            text=f"✅ {self.selected_employee} submitted successfully"
        )

        messagebox.showinfo(
            "Success",
            f"{self.selected_employee}\n\nwas submitted successfully."
        )

        self.load_payroll_file()
        self.search_entry.delete(0, "end")

        self.selected_employee = None
        self.selected_row = None
        self.selected_index = None

        self.selected_label.configure(
            text="No employee selected"
        )

    def fill_submit(self):

        if self.selected_row is None:

            messagebox.showwarning(
                "No Employee Selected",
                "Please select an employee."
            )

            return

        try:

            self.fill_only()

        except Exception as e:

            self.status_label.configure(
                text="❌ Form completion failed"
            )

            messagebox.showerror(
                "Form Completion Error",
                f"The form could not be completed.\n\n"
                f"Employee: {self.selected_employee}\n\n"
                f"Error:\n{str(e)}"
            )

            return

        answer = messagebox.askyesno(
            "Submit",
            f"The form for {self.selected_employee} is completed.\n\nSubmit now?"
        )

        if not answer:
            return

        employee_name = self.selected_employee

        self.airtable.submit_form()

        self.mark_as_completed()

        self.airtable.submit_another_response()

        self.status_label.configure(
            text=f"✅ {employee_name} submitted successfully"
        )
        messagebox.showinfo(
            "Next Employee",
            "Form submitted successfully.\n\nPlease select the next employee."
        )

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = AirtableImporterGUI()
    app.run()