"""Interactive Plotly charts designed with consistent aesthetics and dark styling."""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from .styles import COLORS, PALETTE

LAYOUT_DEFAULTS = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#E2E8F0", family="Plus Jakarta Sans, sans-serif"),
    margin=dict(l=20, r=20, t=40, b=20),
    hoverlabel=dict(
        bgcolor="#1E293B",
        font_size=12,
        font_family="Plus Jakarta Sans, sans-serif"
    ),
)


def district_ranking_bar(district_stats: pd.DataFrame, top_n: int = 22) -> go.Figure:
    """Horizontal bar chart showing median price per m2 by district."""
    data = district_stats.head(top_n).sort_values("median_price_m2", ascending=True)

    fig = go.Figure(go.Bar(
        x=data["median_price_m2"],
        y=data["QuanHuyen"],
        orientation="h",
        marker=dict(
            color=data["median_price_m2"],
            colorscale=[[0, "#1E3A8A"], [0.5, "#3B82F6"], [1, "#60A5FA"]],
            line=dict(color="#2E384D", width=1),
        ),
        hovertemplate="<b>%{y}</b><br>Đơn giá trung vị: <b>%{x:,.1f} Tr/m²</b><extra></extra>",
    ))

    fig.update_layout(
        **LAYOUT_DEFAULTS,
        title=dict(text="<b>Xếp hạng Đơn Giá Trung Vị Theo Quận/Huyện (Triệu/m²)</b>", font_size=14),
        xaxis=dict(title="Triệu VND / m²", gridcolor="#1F2937"),
        yaxis=dict(title=None, showgrid=False),
        height=580,
    )
    return fig


def property_type_donut(type_stats: pd.DataFrame) -> go.Figure:
    """Donut chart displaying the distribution of property types."""
    fig = go.Figure(go.Pie(
        labels=type_stats["LoaiBDS"],
        values=type_stats["count"],
        hole=0.55,
        marker=dict(colors=PALETTE[:len(type_stats)], line=dict(color="#1A1F2E", width=2)),
        textinfo="label+percent",
        hovertemplate="<b>%{label}</b><br>Số lượng: %{value:,} tin<br>Tỷ lệ: %{percent}<extra></extra>",
    ))

    fig.update_layout(
        **LAYOUT_DEFAULTS,
        title=dict(text="<b>Cơ Cấu Nguồn Cung BĐS Theo Loại Hình</b>", font_size=14),
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5),
        height=360,
    )
    return fig


def mean_vs_median_grouped_bar(district_stats: pd.DataFrame, top_n: int = 15) -> go.Figure:
    """Grouped bar chart illustrating the skewness between Mean and Median prices."""
    data = district_stats.head(top_n)

    fig = go.Figure()
    fig.add_trace(go.Bar(
        name="Giá Trung Bình (Mean)",
        x=data["QuanHuyen"],
        y=data["mean_price_ty"],
        marker_color="#EF4444",
        hovertemplate="<b>%{x}</b><br>Mean: <b>%{y:,.1f} Tỷ</b><extra></extra>",
    ))
    fig.add_trace(go.Bar(
        name="Giá Trung Vị (Median)",
        x=data["QuanHuyen"],
        y=data["median_price_ty"],
        marker_color="#10B981",
        hovertemplate="<b>%{x}</b><br>Median: <b>%{y:,.1f} Tỷ</b><extra></extra>",
    ))

    fig.update_layout(
        **LAYOUT_DEFAULTS,
        barmode="group",
        title=dict(text="<b>So sánh Giá Trung Bình (Mean) vs Trung Vị (Median) Theo Quận</b>", font_size=14),
        xaxis=dict(title=None, tickangle=-45, showgrid=False),
        yaxis=dict(title="Giá bán (Tỷ VND)", gridcolor="#1F2937"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        height=420,
    )
    return fig


def price_vs_area_scatter(df: pd.DataFrame, sample_n: int = 3000) -> go.Figure:
    """Scatter plot of Area vs Total Price."""
    sample_df = df.sample(min(len(df), sample_n), random_state=42)

    fig = px.scatter(
        sample_df,
        x="DienTich",
        y="Gia_Ty",
        color="LoaiBDS",
        color_discrete_sequence=PALETTE,
        hover_data={"QuanHuyen": True, "DienTich": ":.1f", "Gia_Ty": ":.2f", "Gia_m2_Trieu": ":.1f"},
        labels={"DienTich": "Diện tích (m²)", "Gia_Ty": "Tổng giá (Tỷ VND)", "LoaiBDS": "Loại BĐS"},
        opacity=0.65,
    )

    fig.update_layout(
        **LAYOUT_DEFAULTS,
        title=dict(text="<b>Tương quan Giữa Diện Tích (m²) & Tổng Giá Bán (Tỷ VND)</b>", font_size=14),
        xaxis=dict(gridcolor="#1F2937", range=[0, min(500, sample_df["DienTich"].quantile(0.98))]),
        yaxis=dict(gridcolor="#1F2937", range=[0, min(80, sample_df["Gia_Ty"].quantile(0.98))]),
        height=450,
    )
    return fig


def price_boxplot_by_type(df: pd.DataFrame) -> go.Figure:
    """Boxplot displaying price distribution per property type."""
    fig = px.box(
        df[df["Gia_Ty"] <= 40],
        x="LoaiBDS",
        y="Gia_Ty",
        color="LoaiBDS",
        color_discrete_sequence=PALETTE,
        points=False,
        labels={"LoaiBDS": "Loại hình", "Gia_Ty": "Giá (Tỷ VND)"},
    )

    fig.update_layout(
        **LAYOUT_DEFAULTS,
        title=dict(text="<b>Phân Bố Giá Theo Từng Loại Hình BĐS (Khoảng ≤ 40 Tỷ)</b>", font_size=14),
        showlegend=False,
        xaxis=dict(title=None, showgrid=False),
        yaxis=dict(title="Tỷ VND", gridcolor="#1F2937"),
        height=380,
    )
    return fig


def factors_correlation_heatmap(df: pd.DataFrame) -> go.Figure:
    """Heatmap showing correlation between structural features and price."""
    cols = ["Gia_Ty", "DienTich", "Gia_m2_Trieu", "MatTien", "DuongVao", "SoTang", "SoPhongNgu"]
    labels = ["Tổng giá", "Diện tích", "Đơn giá/m²", "Mặt tiền", "Đường vào", "Số tầng", "Phòng ngủ"]
    valid_df = df[cols].dropna()
    corr = valid_df.corr().round(2)

    fig = go.Figure(data=go.Heatmap(
        z=corr.values,
        x=labels,
        y=labels,
        colorscale="Blues",
        text=corr.values,
        texttemplate="%{text}",
        textfont={"size": 11},
        hoverongaps=False,
    ))

    fig.update_layout(
        **LAYOUT_DEFAULTS,
        title=dict(text="<b>Ma Trận Tương Quan Cấu Trúc Bất Động Sản</b>", font_size=14),
        height=380,
    )
    return fig


def road_width_bar(df: pd.DataFrame) -> go.Figure:
    """Bar chart comparing median price/m2 by road width category."""
    df_road = df.dropna(subset=["DuongVao", "Gia_m2_Trieu"]).copy()
    df_road["NhomDuong"] = pd.cut(
        df_road["DuongVao"],
        bins=[0, 3.0, 5.0, 10.0, 100.0],
        labels=["Hẻm nhỏ (<3m)", "Hẻm ba gác/ô tô (3-5m)", "Đường rộng (5-10m)", "Mặt tiền lớn (>10m)"]
    )
    road_stats = df_road.groupby("NhomDuong", observed=False).agg(
        median_m2=("Gia_m2_Trieu", "median"),
        count=("MaTin", "count")
    ).reset_index()

    fig = px.bar(
        road_stats,
        x="NhomDuong",
        y="median_m2",
        color="median_m2",
        color_continuous_scale="Blues",
        labels={"NhomDuong": "Loại đường vào", "median_m2": "Đơn giá trung vị (Tr/m²)"},
        text_auto=".1f"
    )
    fig.update_layout(
        **LAYOUT_DEFAULTS,
        title=dict(text="<b>Đơn Giá Theo Độ Rộng Đường Vào (Tr/m²)</b>", font_size=14),
        coloraxis_showscale=False,
        xaxis=dict(title=None, showgrid=False),
        yaxis=dict(title="Triệu VND / m²", gridcolor="#1F2937"),
        height=380,
    )
    return fig

