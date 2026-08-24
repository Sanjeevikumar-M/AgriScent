# AgriScent Hardware Architecture & Sensor Array Wiring

## Microcontroller Edge Node

- **MCU**: ESP-WROOM-32 (32-bit Tensilica LX6, 240 MHz, Built-in Wi-Fi & Bluetooth)
- **Power Supply**: 3.7V 18650 Li-ion battery with TP4056 USB charging module & step-up converter to 5V for MOS heaters.

## Sensor Array Pinout Mapping

| Sensor | Type | Output Pin | Target Gas Sensitivity |
| :--- | :--- | :--- | :--- |
| **MQ-3** | MOS Alcohol/VOC | GPIO 36 (ADC1_0) | Ethanol, Alcohols, Green Leaf Volatiles |
| **MQ-135** | MOS Air Quality | GPIO 39 (ADC1_3) | CO2, Ammonia, General Stress Volatiles |
| **MQ-136** | MOS H2S Sensor | GPIO 34 (ADC1_6) | Hydrogen Sulfide, Wounding VOCs |
| **MQ-7** | MOS Carbon Monoxide | GPIO 35 (ADC1_7) | CO, Esters, Ripening Volatiles |
| **MQ-138** | MOS Solvents Sensor | GPIO 32 (ADC1_4) | Benzene, Organic Solvents, Esters |
| **DHT22** | Digital Temp & Humid | GPIO 4 | Ambient Temp (-40..80°C) & Humidity (0..100%) |
| **Soil Moisture** | Capacitive Sensor | GPIO 33 (ADC1_5) | Soil Water Content (%) |
| **Light Sensor** | LDR / Analog | GPIO 25 (ADC2_8) | Solar Lux |
| **Air Pump** | 5V DC Mini Pump | GPIO 5 | Air Exchange Sampling Chamber |
