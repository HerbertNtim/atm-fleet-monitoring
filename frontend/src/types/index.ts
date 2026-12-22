export type AtmOperationalStatus =
  | "ONLINE"
  | "OFFLINE"
  | "DEGRADED";

export type Connectivity = "CONNECTED" | "DISCONNECTED";

export type HardwareStatus = "HEALTHY" | "FAULT";

export type FaultCode =
  | "HIGH_TEMPERATURE"
  | "LOW_CASH"
  | "NETWORK_DISCONNECTED"
  | "HARDWARE_FAULT"
  | "SENSOR_READING_INVALID";

export type AlarmSeverity = "WARNING" | "CRITICAL";

export type EventStatus = "ACTIVE" | "RESOLVED";

export interface AtmStatus {
  atmId: string;
  messageId: string;
  timestamp: string;
  status: AtmOperationalStatus;
  temperatureC: number | null;
  cashLevelPct: number;
  connectivity: Connectivity;
  hardwareStatus: HardwareStatus;
  detectedFaults: FaultCode[];
  dataSource: string;
}

export interface AlarmEvent {
  eventId: string;
  timestamp: string;
  atmId: string;
  faultCode: FaultCode;
  severity: AlarmSeverity;
  eventStatus: EventStatus;
  message: string;
  dataSource: string;
}

export interface FaultCount {
  faultCode: FaultCode;
  atmCount: number;
}

export interface FleetSummary {
  totalAtms: number;
  onlineAtms: number;
  offlineAtms: number;
  degradedAtms: number;
  faultCounts: FaultCount[];
}
