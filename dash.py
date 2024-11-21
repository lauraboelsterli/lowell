import panel as pn
import query as query
# from data_pipeline import query
import pandas as pd 

# Loads javascript dependencies and configures Panel (required)
pn.extension()

# Set up database path
db_path = "starchive.db"

# Dropdown widget for selecting a term
# term_selector = pn.widgets.Select(name="Select an Astronomimcal Term", options=query.fetch_all_terms(db_path))
term_options = ["None"] + query.fetch_all_terms(db_path)
term_selector = pn.widgets.Select(name="Exact match term search (note the search widgets are not conn. to each other atm)", options=term_options)


# Table for displaying document results
results_table = pn.widgets.Tabulator(name="Results", sizing_mode="stretch_both")

search_input = pn.widgets.TextInput(name="partial match term search", placeholder="Enter term to search...")

results_table = pn.widgets.Tabulator(name="Results", sizing_mode="stretch_both")

# get a date picker 


# exact matches 
# Callback to update the table when a term is selected
def update_table(event):
    term = event.new  # Get selected term
    results = query.fetch_documents_by_term(db_path, term)
    results_table.value = results

# Attach callback to the widget
term_selector.param.watch(update_table, 'value')


# partial matches 
# Callback for search input
def search_callback(event):
    term = event.new.strip() 
    if term:  # Avoid empty searches
        results = query.fetch_documents_by_partial_term(db_path, term)
        results_table.value = results
    else:
        results_table.value = pd.DataFrame()  # Clear results if no term entered

search_input.param.watch(search_callback, 'value')


layout = pn.template.FastListTemplate(
    title="Starchive",
    sidebar=[
        term_selector,search_input
    ],
    theme_toggle=False,
    main=[
                pn.Tabs(
        ("Search the Lowell Archive", results_table),
        ("Viz", None)
        )
    ],
    header_background='#800080'

)

pn.serve(layout)


