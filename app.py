import dash
from dash import dcc, html, Input, Output, State, no_update
from dash.exceptions import PreventUpdate
import base64
import io
import json
from PIL import Image, ImageOps

# Import our custom crypto and steganography functions
from core.crypto import encrypt, decrypt
# (embedding a square QR in the center of the blue channel)
from core.stego import embed_in_blue_channel, extract_blue_channel


# --- App Setup ---
app = dash.Dash(__name__, external_stylesheets=['/assets/style.css'])
app.title = "CryptoCanvas"
server = app.server

# --- Helper Function ---
def pil_to_base64(pil_img, format="PNG"):
    """Converts a PIL Image to a Base64 encoded string for Dash."""
    buffer = io.BytesIO()
    # Handle grayscale images ('L' mode) from QR extraction
    if pil_img.mode == 'L':
        pil_img.save(buffer, format="PNG")
    else:
        pil_img.save(buffer, format="PNG")
        
    encoded_image = base64.b64encode(buffer.getvalue()).decode('utf-8')
    return f"data:image/png;base64,{encoded_image}"

def parse_contents(contents):
    """Parses Dash upload contents into a PIL Image."""
    content_type, content_string = contents.split(',')
    decoded = base64.b64decode(content_string)
    return Image.open(io.BytesIO(decoded))

# --- App Layout ---
app.layout = html.Div(className="container", children=[
    html.Header(className="app-header", children=[
        html.H1("CryptoCanvas 🎨🔒"),
        html.P("Encrypt your secrets directly into viewable art.")
    ]),

    html.Div(className="main-layout", children=[

        # --- Column 1: Encryption ---
        html.Div(className="card", children=[
            html.H2("1. Create CryptoCanvas"),
            html.P("Upload art, add a secret, and set a password."),
            dcc.Upload(id='upload-cover-art', children=html.Div(['Drag andDrop or ', html.A('Select Cover Art')]), className="upload-box"),
            dcc.Textarea(id='input-secret-text', placeholder="Your secret message...", className="textarea"),
            dcc.Input(id='input-password-enc', type='password', placeholder="Enter a strong password...", className="input-field"),
            html.Button('Encrypt & Embed Secret', id='btn-encrypt', className="button-primary"),
            dcc.Loading(id="loading-encrypt", type="circle", children=[html.Div(id='output-encrypt-status')]),
            
            html.Div(id='output-art-container', className="output-art-wrapper", style={'display': 'none'}, children=[
                html.H3("Your CryptoCanvas is Ready"),
                html.Img(id='output-art-img', className="preview-image"),
                html.H4("Encrypted Data Bundle (for copy/paste):"),
                html.Div(id='output-bundle-display'),
                dcc.Download(id='download-art'), 
                html.Button("Download Art", id="btn-download", className="button-secondary")
            ])
        ]),

        # --- Column 2: Decryption ---
        html.Div(className="card", children=[
            html.H2("2. Reveal Secret"),
            html.P("Upload a CryptoCanvas to reveal the hidden data."),
            dcc.Upload(id='upload-crypto-art', children=html.Div(['Drag and Drop or ', html.A('Select Cover Art')]), className="upload-box"),
            
            html.Div(className="image-comparison", children=[
                html.Div([
                    html.H4("Original Art"),
                    html.Img(id='img-crypto-art-orig', className="preview-image")
                ]),
                html.Div([
                    html.H4("Blue Channel (Secret QR)"),
                    html.Img(id='img-crypto-art-filter', className="preview-image"),
                    html.Button("Download Secret QR", id="btn-download-qr", className="button-secondary", style={'marginTop': '10px'}),
                    dcc.Download(id='download-secret-qr')
                ])
            ]),
            
            # --- QR SCANNER SECTION REMOVED ---
            
            html.P("Paste the data bundle (from QR or text) below:"),
            dcc.Textarea(id='input-bundle-text', placeholder="Paste data bundle manually...", className="textarea"),
            dcc.Input(id='input-password-dec', type='password', placeholder="Enter password to decrypt...", className="input-field"),
            html.Button('Decrypt Secret', id='btn-decrypt', className="button-primary"),
            dcc.Loading(id="loading-decrypt", type="circle", children=[html.Div(id='output-decrypt-status')])
        ])
    ]), # <-- End of main-layout Div

    # --- JAVASCRIPT SCANNER BRIDGE REMOVED ---

]) # <-- This is the final closing bracket for app.layout

# --- Callbacks ---

# Callback 1: Encrypt & Embed
@app.callback(
    [Output('output-art-container', 'style'),
     Output('output-art-img', 'src'),
     Output('output-bundle-display', 'children'),
     Output('output-encrypt-status', 'children')],
    [Input('btn-encrypt', 'n_clicks')],
    [State('upload-cover-art', 'contents'),
     State('input-secret-text', 'value'),
     State('input-password-enc', 'value')]
)
def handle_encrypt_embed(n_clicks, cover_art_contents, secret_text, password):
    if not n_clicks: raise PreventUpdate
    if not all([cover_art_contents, secret_text, password]):
        return no_update, no_update, no_update, html.P("Error: Please fill all fields.", className="error-text")
    try:
        cover_img = parse_contents(cover_art_contents)
        encrypted_bundle_json = encrypt(secret_text, password)
        # This uses the 'embed_in_blue_channel' from your stegan_art.py
        final_art_img = embed_in_blue_channel(cover_img, encrypted_bundle_json) 
        display_src = pil_to_base64(final_art_img)
        output_bundle_component = dcc.Textarea(
            value=encrypted_bundle_json, readOnly=True, className="textarea",
            rows=5, style={'font-family': 'monospace'}
        )
        return {'display': 'block'}, display_src, output_bundle_component, html.P("Encryption successful!", className="success-text")
    except Exception as e:
        print(f"Encryption error: {e}")
        return no_update, no_update, no_update, html.P(f"Error: {e}", className="error-text")

# Callback 2: Handle Art Download Button
@app.callback(
    Output('download-art', 'data'),
    [Input('btn-download', 'n_clicks')],
    [State('output-art-img', 'src')], 
    prevent_initial_call=True
)
def handle_art_download(n_clicks, image_src):
    if not n_clicks or not image_src: raise PreventUpdate
    try:
        content_type, content_string = image_src.split(',')
        decoded_data = base64.b64decode(content_string)
        return dcc.send_bytes(decoded_data, "CryptoCanvas.png")
    except Exception as e:
        print(f"Download error: {e}"); return no_update

# Callback 3: Upload & Filter (Reveal Blue Channel)
@app.callback(
    [Output('img-crypto-art-orig', 'src'),
     Output('img-crypto-art-filter', 'src')],
    [Input('upload-crypto-art', 'contents')]
)
def handle_reveal(art_contents):
    if not art_contents: raise PreventUpdate
    try:
        art_img = parse_contents(art_contents)
        # Uses the 'extract_blue_channel' from your stegan_art.py
        blue_channel_img = extract_blue_channel(art_img) 
        orig_src = pil_to_base64(art_img) 
        filter_src = pil_to_base64(blue_channel_img) 
        return orig_src, filter_src
    except Exception as e:
        print(f"Filter error: {e}"); return no_update, no_update

# Callback 4: Handle QR Download Button
@app.callback(
    Output('download-secret-qr', 'data'),
    Input('btn-download-qr', 'n_clicks'),
    State('img-crypto-art-filter', 'src'), 
    prevent_initial_call=True
)
def handle_qr_download(n_clicks, qr_image_src):
    if not n_clicks or not qr_image_src: raise PreventUpdate
    try:
        content_type, content_string = qr_image_src.split(',')
        decoded_data = base64.b64decode(content_string)
        return dcc.send_bytes(decoded_data, "SecretQR.png")
    except Exception as e:
        print(f"Download QR error: {e}"); return no_update

# Callback 5: Decrypt Secret
@app.callback(
    Output('output-decrypt-status', 'children'),
    [Input('btn-decrypt', 'n_clicks')],
    [State('input-bundle-text', 'value'),
     State('input-password-dec', 'value')]
)
def handle_decrypt(n_clicks, bundle_json, password):
    if not n_clicks: raise PreventUpdate
    if not all([bundle_json, password]):
        return html.P("Error: Please paste the data bundle and enter the password.", className="error-text")
    try:
        decrypted_text = decrypt(bundle_json, password)
        if decrypted_text is None:
            return html.P("Decryption Failed: Invalid password or corrupt data.", className="error-text")
        else:
            return html.Div([
                html.H4("Success! Secret Revealed:"),
                html.P(f'"{decrypted_text}"', className="success-text-box")
            ])
    except json.JSONDecodeError:
        return html.P("Error: The pasted data bundle is not valid JSON.", className="error-text")
    except Exception as e:
        return html.P(f"An unexpected error occurred: {e}", className="error-text")

# --- Run the App ---
if __name__ == '__main__':
    app.run(debug=True)