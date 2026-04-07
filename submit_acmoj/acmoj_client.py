#!/usr/bin/env python3
# Minimal ACMOJ API client for submit/status/abort
import requests
import json
import argparse
import os
from typing import Dict, Any, Optional
from datetime import datetime

class ACMOJClient:
    def __init__(self, access_token: str):
        self.api_base = "https://acm.sjtu.edu.cn/OnlineJudge/api/v1"
        self.headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/x-www-form-urlencoded",
            "User-Agent": "ACMOJ-Python-Client/2.2"
        }
        self.submission_log_file = '/workspace/submission_ids.log'

    def _make_request(self, method: str, endpoint: str, data: Optional[Dict[str, Any]] = None,
                      params: Optional[Dict[str, Any]] = None) -> Optional[Dict[str, Any]]:
        url = f"{self.api_base}{endpoint}"
        try:
            proxies = {"https": None, "http": None}
            if method.upper() == "GET":
                resp = requests.get(url, headers=self.headers, params=params, timeout=10, proxies=proxies)
            elif method.upper() == "POST":
                resp = requests.post(url, headers=self.headers, data=data, timeout=10, proxies=proxies)
            else:
                print(f"Unsupported HTTP method: {method}")
                return None
            if resp.status_code == 204:
                return {"status": "success", "message": "Operation successful"}
            resp.raise_for_status()
            return resp.json() if resp.content else {"status": "success"}
        except requests.exceptions.RequestException as e:
            print(f"API Request failed: {e}")
            try:
                print(f"Response text: {resp.text}")
            except Exception:
                pass
            return None

    def _save_submission_id(self, submission_id: int) -> None:
        try:
            ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            with open(self.submission_log_file, 'a') as f:
                f.write(json.dumps({"timestamp": ts, "submission_id": submission_id}) + "\n")
            print(f"✅ Submission ID {submission_id} saved to {self.submission_log_file}")
        except Exception as e:
            print(f"⚠️ Warning: Failed to save submission ID: {e}")

    def submit_code(self, problem_id: int, language: str, code_text: str) -> Optional[Dict[str, Any]]:
        data = {"language": language, "code": code_text}
        result = self._make_request("POST", f"/problem/{problem_id}/submit", data=data)
        if result and 'id' in result:
            self._save_submission_id(result['id'])
        return result

    def get_submission_detail(self, submission_id: int) -> Optional[Dict[str, Any]]:
        return self._make_request("GET", f"/submission/{submission_id}")

    def abort_submission(self, submission_id: int) -> Optional[Dict[str, Any]]:
        return self._make_request("POST", f"/submission/{submission_id}/abort")


def main():
    parser = argparse.ArgumentParser(description="ACMOJ API Client")
    parser.add_argument("--token", default=os.environ.get("ACMOJ_TOKEN"), help="ACMOJ Access Token")
    sub = parser.add_subparsers(dest="command", required=True)

    p_submit = sub.add_parser("submit", help="Submit a source file")
    p_submit.add_argument("--problem-id", type=int, required=True)
    p_submit.add_argument("--language", type=str, required=True)
    p_submit.add_argument("--code-file", type=str, required=True)

    p_status = sub.add_parser("status", help="Query submission status")
    p_status.add_argument("--submission-id", type=int, required=True)

    p_abort = sub.add_parser("abort", help="Abort a submission")
    p_abort.add_argument("--submission-id", type=int, required=True)

    args = parser.parse_args()
    if not args.token:
        print("Error: Access token not provided. Use --token or set ACMOJ_TOKEN.")
        return

    client = ACMOJClient(args.token)

    if args.command == "submit":
        try:
            with open(args.code_file, 'r', encoding='utf-8') as f:
                code_text = f.read()
        except FileNotFoundError:
            print(f"Error: Code file not found at {args.code_file}")
            exit(1)
        except Exception as e:
            print(f"Error: Failed to read code file: {e}")
            exit(1)
        result = client.submit_code(args.problem_id, args.language, code_text)
    elif args.command == "status":
        result = client.get_submission_detail(args.submission_id)
    elif args.command == "abort":
        result = client.abort_submission(args.submission_id)
    else:
        result = None

    if result is not None:
        print(json.dumps(result))
    else:
        exit(1)

if __name__ == "__main__":
    main()
