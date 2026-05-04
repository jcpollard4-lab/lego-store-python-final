"""
Name: Jack Pollard
CS230: Section 5
Data: LegoUSACanada
URL: [POST LINK HERE]
Description: This program explores Lego store locations across the US and Canada. Users can compare store counts by state
with an interactive bar chart, view all stores on a map with hover tooltips, see a US Canada pie chart breakdown, and
look up stores by country and state or province with dropdowns. This was difficult to create, but I enjoyed the
investigating process of researching new things, as seen in my references below.

References:
Help with menu sidebar  : https://www.youtube.com/watch?v=flFy5o-2MvI
Help with menu sidebar  : https://github.com/victoryhb/streamlit-option-menu
Icons for menu sidebar  : https://icons.getbootstrap.com/
Columns for home page   : https://docs.streamlit.io/develop/api-reference/layout/st.columns
Bar chart help          : https://docs.streamlit.io/develop/api-reference/charts/st.bar_chart
Slider help             : https://docs.streamlit.io/develop/api-reference/widgets/st.slider
Map help                : https://docs.streamlit.io/develop/api-reference/charts/st.map
Pie chart help          : https://www.w3schools.com/python/matplotlib_pie_charts.asp
Pivot table help        : https://github.com/streamlit/streamlit-pivot-table
Tabs help               : https://docs.streamlit.io/develop/api-reference/layout/st.tabs
Tooltip help            : https://discuss.streamlit.io/t/tooltip-and-labels-in-pydeck-chart/1727/4
Terminal codes: 'pip install openpyxl' 'pip install streamlit-pivot'
"""

# IMPORT TOOLS
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st
import pydeck as pdk


# SET IMAGE
legoLogo = "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQFVPcHGroySXhQpz_2eB-C9pmYwLtDQ4e6lQ&s"


st.set_page_config(
    page_title = "Lego Store Explorer",
    page_icon = legoLogo
)


# [FUNCCALL2]
def loadData():
    df = pd.read_excel("LegoUSACanada.xlsx")
    return df
df = loadData()


# [FUNC2P]
def getStoreCount(dataframe, country = "USA"):
    filtered = dataframe[dataframe["Country"] == country]
    counts = filtered["State"].value_counts()
    return counts.sort_values()


#[FUNCRETURN2]
def getMinMaxStates(counts):
    return counts.idxmin(), counts.idxmax()


# CREATE SIDEBAR
from streamlit_option_menu import option_menu
with st.sidebar:
    st.image(legoLogo, width = 100)
    st.markdown("-----")
    # [ST3]
    selected=option_menu(
        menu_title = "Menu",
        options = ["Home", "State Comparison", "Map", "USA vs Canada", "Find a Store", "Thank You"],
        icons = ["house-fill", "bar-chart-fill", "map-fill", "pie-chart-fill", "search", "arrow-through-heart"],
        default_index = 0,
    )

# HOME PAGE
if selected == "Home":
    st.title(f"Lego Store Explorer: USA & Canada")
    st.image(legoLogo)
    st.subheader("Discover Lego Stores Near You!")
    st.markdown("Welcome to the Lego Store Explorer! This site lets you see data on every lego location in the United States and Canada.\n\nUse the sidebar menu to navigate around... ENJOY!")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Lego Stores", len(df))
    with col2:
        st.metric("States & Provinces", df["State"].nunique())
    with col3:
        # [MAXMIN]
        maxState = df[df["Country"] == "USA"]["State"].value_counts().idxmax()
        maxCount = df[df["Country"] == "USA"]["State"].value_counts().max()
        st.metric("Most Stores in One State", f"{maxState} ({maxCount})")
    st.markdown("-----")
    st.caption("CS 230 Final Project - Lego Stores in USA and Canada\nJack Pollard")


# STATE COMPARISON PAGE
elif selected == "State Comparison":
    st.title(f"Lego Store Count By State")
    st.subheader("Use the filters below to compare how many Lego stores between states")
    st.markdown("-----\nFilters")
    allCounts = getStoreCount(df, country = "USA")
    #[LISTCOMP]
    topFive = [s for s in allCounts.head(5).index]
    usaStates = sorted(df[df["Country"] == "USA"]["State"].unique().tolist())
    columnA, columnB = st.columns([2, 1])
    with columnA:
        selectedStates = st.multiselect(
            "Select states to compare:",
            options = usaStates,
            default = topFive
        )
    with columnB:
        minStores = st.slider(
            "Minimum Stores:",
            min_value = 1,
            max_value = int(allCounts.max()),
        )
    st.markdown("-----")
    if not selectedStates:
        st.warning("Please select at least one state.")
    else:
        counts = getStoreCount(df, country = "USA")
        counts = counts[counts.index.isin(selectedStates)]
        counts = counts[counts >= minStores]
        if counts.empty:
            st.warning("No states match your filters. Try lowering the minimum store count.")
        else:
            minState, maxState = getMinMaxStates(counts)
            st.write(f"Out of states you selected, {maxState} has the most stores with {counts[maxState]} and {minState} has the fewest stores with {counts[minState]}.")
            # [CHART1]
            plt.figure(figsize = (10, 5))
            plt.bar(counts.index, counts.values, linewidth = 0.8)
            plt.xlabel("State", fontsize = 12, fontweight = "bold")
            plt.ylabel("Number of Lego Stores", fontsize = 12, fontweight = "bold")
            plt.title("Lego Store Count by State", fontsize = 15, fontweight = "bold", color = "#E3000B")
            plt.ylim(0, counts.max() + 2)
            st.pyplot(plt)
            # [SORT]
            dfTable = counts.reset_index()
            dfTable.columns = ["State", "Store Count"]
            st.subheader("Store Counts Table")
            st.dataframe(dfTable)


# MAP PAGE
# MAP PAGE
elif selected == "Map":
    st.title(f"Lego Store Map")
    st.write("Explore every Lego store location! Hover over a dot to see store details.")
    column1, column2 = st.columns([1, 1])
    with column1:
        # [ST1]
        countryChoice = st.selectbox(
            "Show stores from:",
            options = ["USA Only", "Canada Only", "Both"]
        )
    with column2:
        # [ST2]
        latitudeRange = st.slider(
            "Latitude Range: drag to zoom into a region - lower = further south, higher = further north",
            min_value = 20.0,
            max_value = 60.0,
            value = (25.0, 50.0),
            step = 1.0,
        )
    
    # [FILTER1]
    if countryChoice == "USA Only":
        dfMap = df[df["Country"] == "USA"].copy()
    elif countryChoice == "Canada Only":
        dfMap = df[df["Country"] == "CAN"].copy()
    else:
        dfMap = df.copy()
    # [FILTER2]
    dfMap = dfMap[(dfMap["Latitude"] >= latitudeRange[0]) & (dfMap["Latitude"] <= latitudeRange[1])]
    st.markdown(f"Showing {len(dfMap)} Stores")
    # [DICTMETHOD]
    mapColor = {
        "USA": [0, 108, 183, 200],
        "CAN": [227, 0, 11, 200]
    }
    dfMap = dfMap.copy()
    dfMap = dfMap.reset_index(drop = True)
    # [ITERLOOP]
    dfMap["color"] = [[0, 108, 183, 200] if c == "USA" else [227, 0, 11, 200] for c in dfMap["Country"]]
    st.markdown("Color Legend")
    # [DICTMETHOD]
    for country, color in mapColor.items():
        r, g, b = color[0], color[1], color[2]
        st.markdown(
            f'<span style="color:rgb({r},{g},{b}); font-size:18px;">●</span> {country}',
            unsafe_allow_html=True,
        )
    if dfMap.empty:
        st.warning("Sorry - no Lego stores match these filters.")
    else:
        # [MAP]
        layer = pdk.Layer(
            "ScatterplotLayer",
            data = dfMap,
            get_position = ["Longitude", "Latitude"],
            get_fill_color = "color",
            get_radius = 25000,
            pickable = True,
            auto_highlight = True,
        )
        view = pdk.ViewState(
            latitude = dfMap["Latitude"].mean(),
            longitude = dfMap["Longitude"].mean(),
            zoom = 3,
        )
        tooltip = {
            "html": "<b>{Store Name}</b><br/>{City}, {State}<br/>{Country}",
            "style": {"backgroundColor": "#006CB7", "color": "white"},
        }
        st.pydeck_chart(pdk.Deck(
            layers = [layer],
            initial_view_state = view,
            tooltip = tooltip,
        ))


# USA VS CANADA PAGE
elif selected == "USA vs Canada":
    st.title(f"USA vs Canada Store Breakdown")
    st.subheader("How do Lego stores compare between the two countries?")
    countryCounts = df["Country"].value_counts()
    usaCount = countryCounts.get("USA", 0)
    canCount = countryCounts.get("CAN", 0)
    total = usaCount + canCount
    column1, column2 = st.columns([1, 1])
    with column1:
        # [CHART2]
        plt.figure(figsize = (5,5))
        plt.pie(
            [usaCount, canCount],
            labels = ["USA", "Canada"],
            colors = ["#006CB7", "#E3000B"],
            explode = (0.025, 0.025),
            autopct = "%1.1f%%",
        )
        plt.title("Lego Stores by Country", fontsize = 15, fontweight = "bold")
        st.pyplot(plt)
    st.subheader("Statistics")
    st.metric("USA Stores: ", usaCount)
    st.metric("Canada Stores: ", canCount)
    st.metric("Total Stores: ", total)
    usaPercent = round(usaCount / total * 100, 1)
    canPercent = round(canCount / total * 100, 1)
    st.write(f"The USA accounts for {usaPercent}% of all Lego stores between the two countries, with {usaCount}. Meanwhile Canada holds {canPercent}%, with {canCount} stores. Despite having a much smaller population, Canada still has stores in {df[df['Country'] == 'CAN']['State'].nunique()} provinces")
    st.markdown("-----")
    # [PIVOTTABLE]
    pivot = df.pivot_table(index = "Country", columns = "State", fill_value = 0, aggfunc = "size")
    # [LAMBDA]
    breakdown = (
        df.groupby(["Country", "State"])
        .size()
        .reset_index(name = "Count")
        .sort_values("Count", ascending = False, key = lambda x: x)
    )
    # [COLUMNS]
    breakdown["Location"] = breakdown["State"] + ", " + breakdown["Country"]
    maxRow = breakdown.loc[breakdown["Count"].idxmax()]
    minRow = breakdown.loc[breakdown["Count"].idxmin()]
    st.subheader("Stores per State / Province")
    st.write(f"The state/province with the most stores is {maxRow['State']} with {maxRow['Count']}.\n The state/province with the least amount of stores is {minRow['State']} with {minRow['Count']}")
    tab1, tab2 = st.tabs(["USA by State", "Canada by Province"])
    with tab1:
        dfUSA = breakdown[breakdown["Country"] == "USA"][["State", "Count"]].reset_index(drop = True)
        st.dataframe(dfUSA)
    with tab2:
        dfCAN = breakdown[breakdown["Country"] == "CAN"][["State", "Count"]].reset_index(drop=True)
        dfCAN.columns = ["Province", "Count"]
        st.dataframe(dfCAN)


# FIND A STORE PAGE
elif selected == "Find a Store":
    st.title(f"Find a Lego Store")
    st.subheader("Search for Lego stores by country and state or province")
    column1, column2 = st.columns([1, 1])
    with column1:
        countryChoice = st.selectbox(
            "Select Country: ", ["USA", "CAN", "Both"]
        )
    with column2:
        if countryChoice == "USA":
            states = sorted(df[df["Country"] == "USA"]["State"].unique())
            dfStore = df[df["Country"] == "USA"].copy()
        elif countryChoice == "CAN":
            states = sorted(df[df["Country"] == "CAN"]["State"].unique())
            dfStore = df[df["Country"] == "CAN"].copy()
        else:
            states = sorted(df["State"].unique())
            dfStore = df.copy()
        stateChoice = st.selectbox("Select State / Province", states)
        dfStore = dfStore[dfStore["State"] == stateChoice]
        st.markdown(f"Showing {len(dfStore)} stores below")
        if dfStore.empty:
            st.warning("No stores found for this selection.")
        else:
            dfFinal = dfStore[["Store Name", "City", "State", "Zip", "Country"]].reset_index(drop = True)
            st.dataframe(dfFinal)



# THANK YOU PAGE
elif selected == "Thank You":
    st.title(f"Thank you for exploring this page about Lego Stores in America and Canada.")
    st.image(legoLogo)



