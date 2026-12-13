import Foundation
import CoreWLAN

let client = CWWiFiClient.shared()
guard let wifi = client.interface() else {
    print("Wi-Fi interface unavailable.")
    exit(1)
}
let count = Int(CommandLine.arguments.dropFirst().first ?? "10") ?? 10
guard (1...3600).contains(count) else { exit(2) }
print("Time       Channel  RSSI dBm   Noise dBm    Est. SNR dB       Width MHz")
for i in 0..<count {
    let time = Date.now.formatted(date: .omitted, time: .standard)
    if wifi.powerOn(), let channel = wifi.wlanChannel() {
        let signal = wifi.rssiValue(), noise = wifi.noiseMeasurement()
        let validSignal = (-127 ... -1).contains(signal)
        let validNoise = (-127 ... -1).contains(noise)
        let snr = validSignal && validNoise ? String(signal-noise) : "n/a"
        let width: String
        switch channel.channelWidth {
        case .width20MHz: width = "20"
        case .width40MHz: width = "40"
        case .width80MHz: width = "80"
        case .width160MHz: width = "160"
        default: width = "n/a"
        }
        print("\(time)    \(channel.channelNumber)       \(validSignal ? String(signal) : "n/a")         \(validNoise ? String(noise) : "n/a")          \(snr)                \(width)")
    } else {
        print("\(time)    Channel unavailable")
    }
    if i+1<count { Thread.sleep(forTimeInterval: 1) }
}
