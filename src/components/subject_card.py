from html import escape

import streamlit as st


def subject_card(name, code, section, stats=None, footer_callback=None):
    # Names and codes are typed by users, so they must be escaped.
    html = (
        '<div style="background:white; border:1px solid black; border-left:8px solid #EB459E; '
        'padding:25px; border-radius:20px; margin-bottom:20px;">'
        f'<h3 style="margin:0; color:#1e293b; font-size:1.5rem">{escape(str(name))}</h3>'
        '<p style="color:#64748b; margin:10px 0;">Code : '
        '<span style="background:#E0E3FF; color:#5865F2; padding:2px 8px; border-radius:5px;">'
        f'{escape(str(code))}</span> | Section : {escape(str(section))}</p>'
    )

    if stats:
        html += '<div style="display:flex; gap:8px; flex-wrap:wrap;">'
        for icon, label, value in stats:
            html += (
                '<div style="background:#EB459E10; padding:5px 12px; border-radius:12px; '
                f'font-size:0.9rem; color:#31333F;">{icon} <b>{value}</b> {label}</div>'
            )
        html += "</div>"

    html += "</div>"
    st.html(html)

    if footer_callback:
        footer_callback()
