import json
import time

import jwt
import streamlit as st


def _normalize_jwt(token: str) -> str:
    token = (token or "").strip().strip('"').strip("'")
    if token.lower().startswith("bearer "):
        token = token[7:].strip()
    return "".join(token.split())


def _parse_json(text: str) -> dict:
    text = (text or "").strip()
    if not text:
        raise ValueError("Payload JSON is empty.")
    try:
        data = json.loads(text)
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON: {e.msg} at line {e.lineno}, column {e.colno}") from e
    if not isinstance(data, dict):
        raise ValueError("Payload must be a JSON object, e.g. {\"school_id\": \"...\"}")
    return data


def _pretty_json(obj) -> str:
    return json.dumps(obj, indent=2, sort_keys=True, ensure_ascii=False)


st.set_page_config(page_title="JWT Sign / Verify", layout="wide")
st.title("JWT Sign / Verify")
st.caption("HS256 — enter your **secret** and **JSON payload** to sign, or paste a JWT to decode.")

tab_sign, tab_verify = st.tabs(["Sign (secret + JSON → JWT)", "Verify (secret + JWT → JSON)"])

# --- Sign ---
with tab_sign:
    col_in, col_out = st.columns([1, 1], gap="large")

    with col_in:
        st.subheader("Sign")
        sign_secret = st.text_input("Secret key", type="password", key="sign_secret")
        sign_payload = st.text_area(
            "JSON payload",
            height=320,
            placeholder='{\n  "school_id": "abc",\n  "amount": 2,\n  "callback_url": "https://example.com"\n}',
            key="sign_payload",
            help="Any valid JSON object — you choose the fields.",
        )
        sign_btn = st.button("Generate sign (JWT)", type="primary", use_container_width=True, key="sign_btn")

    with col_out:
        st.subheader("Result")
        if sign_btn:
            try:
                if not sign_secret:
                    raise ValueError("Secret key is required.")
                payload = _parse_json(sign_payload)
                token = jwt.encode(payload, sign_secret, algorithm="HS256")
                st.text_area("sign (JWT)", value=token, height=140, key="sign_out_token")
                st.json({"header": jwt.get_unverified_header(token), "payload": payload})
            except Exception as e:
                st.error(str(e))
        else:
            st.info("Enter secret + JSON, then click **Generate sign**.")

# --- Verify ---
with tab_verify:
    col_in, col_out = st.columns([1, 1], gap="large")

    with col_in:
        st.subheader("Verify / decode")
        verify_secret = st.text_input("Secret key", type="password", key="verify_secret")
        verify_token = st.text_area(
            "sign (JWT)",
            height=200,
            placeholder="paste JWT here",
            key="verify_token",
        )
        verify_signature = st.checkbox("Verify signature with secret", value=True, key="verify_sig")
        verify_btn = st.button("Decode JWT", type="primary", use_container_width=True, key="verify_btn")

    with col_out:
        st.subheader("Result")
        if verify_btn:
            try:
                token = _normalize_jwt(verify_token)
                if not token:
                    raise ValueError("JWT is required.")
                if token.count(".") != 2:
                    raise ValueError("Invalid JWT format (need header.payload.signature).")

                header = jwt.get_unverified_header(token)

                if verify_signature:
                    if not verify_secret:
                        raise ValueError("Secret key is required to verify signature.")
                    payload = jwt.decode(
                        token,
                        verify_secret,
                        algorithms=["HS256"],
                        options={"verify_signature": True},
                    )
                    st.success("Signature valid.")
                else:
                    payload = jwt.decode(
                        token,
                        key="",
                        algorithms=["HS256"],
                        options={
                            "verify_signature": False,
                            "verify_exp": False,
                            "verify_nbf": False,
                            "verify_iat": False,
                            "verify_aud": False,
                            "verify_iss": False,
                        },
                    )
                    st.warning("Decoded without verifying signature.")

                st.text_area("JSON payload", value=_pretty_json(payload), height=320, key="verify_out_payload")
                st.json({"header": header, "payload": payload})
            except jwt.InvalidSignatureError:
                st.error("Invalid signature — wrong secret or token changed.")
            except jwt.ExpiredSignatureError:
                st.error("Token expired (exp claim).")
            except jwt.DecodeError:
                st.error("Could not decode JWT — check format.")
            except Exception as e:
                st.error(str(e))
        else:
            st.info("Enter secret + JWT, then click **Decode JWT**.")
