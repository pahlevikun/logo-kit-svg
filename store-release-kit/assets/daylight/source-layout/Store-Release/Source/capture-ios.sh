#!/bin/bash
set -euo pipefail
export DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer
sim=$1
target=$2
display=$3
app=$4
output=$(cd "$(dirname "$0")" && pwd)/Captures
bundle=$(/usr/libexec/PlistBuddy -c "Print CFBundleIdentifier" "$app/Info.plist")
mkdir -p "$output"
xcrun simctl bootstatus "$sim" -b
xcrun simctl install "$sim" "$app"
xcrun simctl status_bar "$sim" override --time 9:41 --dataNetwork wifi --wifiMode active --wifiBars 3 --batteryState discharging --batteryLevel 100
for scene in ${CAPTURE_SCENES:-today water trends report}; do
  xcrun simctl launch --terminate-running-process "$sim" "$bundle" -uitest-example -uitest-plus -CapturePanel "$scene"
  sleep 11
  xcrun simctl io "$sim" screenshot --mask=ignored --display="$display" "$output/$target-$scene.png"
  if [[ "$target" == ipad ]]; then
    xcrun simctl io "$sim" recordVideo --codec=h264 --mask=ignored --display="$display" --force "$output/$target-$scene.mov" &
    recording=$!
    sleep 4
    kill -INT "$recording"
    wait "$recording"
  fi
done
