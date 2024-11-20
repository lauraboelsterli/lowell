import panel as pn
import data_pipeline.query as query
import pandas as pd 

# Loads javascript dependencies and configures Panel (required)
pn.extension()

# Set up database path
db_path = "starchive.db"

# Dropdown widget for selecting a term
term_selector = pn.widgets.Select(name="Select Term", options=query.fetch_all_terms(db_path))

# Table for displaying document results
results_table = pn.widgets.Tabulator(name="Results", sizing_mode="stretch_both")

search_input = pn.widgets.TextInput(name="Search Term", placeholder="Enter term to search...")

search_input = pn.widgets.TextInput(name="Search Term", placeholder="Enter term to search...")

results_table = pn.widgets.Tabulator(name="Results", sizing_mode="stretch_both")

# Callback to update the table when a term is selected
def update_table(event):
    term = event.new  # Get selected term
    results = query.fetch_documents_by_term(db_path, term)
    results_table.value = results

# Attach callback to the widget
term_selector.param.watch(update_table, 'value')

# Callback for search input
def search_callback(event):
    term = event.new.strip() 
    if term:  # Avoid empty searches
        results = query.fetch_documents_by_partial_term(db_path, term)
        results_table.value = results
    else:
        results_table.value = pd.DataFrame()  # Clear results if no term entered

search_input.param.watch(search_callback, 'value')

# layout
app_layout = pn.Column(
    pn.pane.Markdown("# Starchive"),
    term_selector,
    search_input,
    results_table,
)


pn.serve(app_layout)


