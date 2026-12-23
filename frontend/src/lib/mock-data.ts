import type {
  AlarmEvent,
  AtmStatus,
  FleetSummary,
} from "@/types";

export const mockFleetSummary: FleetSummary = {
  totalAtms: 20,
  onlineAtms: 15,
  offlineAtms: 2,
  degradedAtms: 3,
  faultCounts: [
    { faultCode: "HIGH_TEMPERATURE", atmCount: 3 },
    { faultCode: "LOW_CASH", atmCount: 4 },
    { faultCode: "NETWORK_DISCONNECTED", atmCount: 2 },
    { faultCode: "HARDWARE_FAULT", atmCount: 1 },
    { faultCode: "SENSOR_READING_INVALID", atmCount: 1 },
  ],
};

const timestamp = "2026-12-22T19:55:00Z";

function createAtm(
  atmId: string,
  status: AtmStatus["status"],
  temperatureC: number | null,
  cashLevelPct: number,
  connectivity: AtmStatus["connectivity"],
  hardwareStatus: AtmStatus["hardwareStatus"],
  detectedFaults: AtmStatus["detectedFaults"] = [],
): AtmStatus {
  return {
    atmId,
    messageId: `MSG-${atmId.slice(-3)}`,
    timestamp,
    status,
    temperatureC,
    cashLevelPct,
    connectivity,
    hardwareStatus,
    detectedFaults,
    dataSource: "SYNTHETIC_SIMULATION",
  };
}

export const mockAtmStatuses: AtmStatus[] = [
  createAtm("ATM-001", "ONLINE", 34.5, 78, "CONNECTED", "HEALTHY"),
  createAtm("ATM-002", "OFFLINE", 31.2, 64, "DISCONNECTED", "HEALTHY", [
    "NETWORK_DISCONNECTED",
  ]),
  createAtm("ATM-003", "DEGRADED", 44.2, 55, "CONNECTED", "HEALTHY", [
    "HIGH_TEMPERATURE",
  ]),
  createAtm("ATM-004", "ONLINE", 32.8, 9, "CONNECTED", "HEALTHY", [
    "LOW_CASH",
  ]),
  createAtm("ATM-005", "DEGRADED", 33.6, 71, "CONNECTED", "FAULT", [
    "HARDWARE_FAULT",
  ]),
  createAtm("ATM-006", "ONLINE", 35.1, 82, "CONNECTED", "HEALTHY"),
  createAtm("ATM-007", "DEGRADED", null, 48, "CONNECTED", "HEALTHY", [
    "SENSOR_READING_INVALID",
  ]),
  createAtm("ATM-008", "ONLINE", 30.9, 92, "CONNECTED", "HEALTHY"),
  createAtm("ATM-009", "ONLINE", 31.8, 65, "CONNECTED", "HEALTHY"),
  createAtm("ATM-010", "ONLINE", 33.2, 73, "CONNECTED", "HEALTHY"),
  createAtm("ATM-011", "ONLINE", 32.4, 58, "CONNECTED", "HEALTHY"),
  createAtm("ATM-012", "ONLINE", 34.1, 81, "CONNECTED", "HEALTHY"),
  createAtm("ATM-013", "OFFLINE", 30.5, 42, "DISCONNECTED", "HEALTHY", [
    "NETWORK_DISCONNECTED",
  ]),
  createAtm("ATM-014", "ONLINE", 35.4, 88, "CONNECTED", "HEALTHY"),
  createAtm("ATM-015", "ONLINE", 36.0, 69, "CONNECTED", "HEALTHY"),
  createAtm("ATM-016", "ONLINE", 33.8, 7, "CONNECTED", "HEALTHY", [
    "LOW_CASH",
  ]),
  createAtm("ATM-017", "ONLINE", 34.6, 11, "CONNECTED", "HEALTHY", [
    "LOW_CASH",
  ]),
  createAtm("ATM-018", "ONLINE", 43.7, 62, "CONNECTED", "HEALTHY", [
    "HIGH_TEMPERATURE",
  ]),
  createAtm("ATM-019", "ONLINE", 32.1, 54, "CONNECTED", "HEALTHY"),
  createAtm("ATM-020", "ONLINE", 44.0, 10, "CONNECTED", "HEALTHY", [
    "HIGH_TEMPERATURE",
    "LOW_CASH",
  ]),
];


export const mockAlarmEvents: AlarmEvent[] = [
  {
    eventId: "EVT-001",
    timestamp: "2026-12-22T19:54:00Z",
    atmId: "ATM-003",
    faultCode: "HIGH_TEMPERATURE",
    severity: "WARNING",
    eventStatus: "ACTIVE",
    message: "ATM temperature exceeded the configured threshold.",
    dataSource: "SYNTHETIC_SIMULATION",
  },
  {
    eventId: "EVT-002",
    timestamp: "2026-12-22T19:50:00Z",
    atmId: "ATM-002",
    faultCode: "NETWORK_DISCONNECTED",
    severity: "CRITICAL",
    eventStatus: "ACTIVE",
    message: "ATM network connection lost.",
    dataSource: "SYNTHETIC_SIMULATION",
  },
  {
    eventId: "EVT-003",
    timestamp: "2026-12-22T19:48:00Z",
    atmId: "ATM-005",
    faultCode: "HARDWARE_FAULT",
    severity: "CRITICAL",
    eventStatus: "ACTIVE",
    message: "Hardware fault detected.",
    dataSource: "SYNTHETIC_SIMULATION",
  },
  {
    eventId: "EVT-004",
    timestamp: "2026-12-22T19:40:00Z",
    atmId: "ATM-007",
    faultCode: "SENSOR_READING_INVALID",
    severity: "WARNING",
    eventStatus: "ACTIVE",
    message: "Invalid temperature sensor reading.",
    dataSource: "SYNTHETIC_SIMULATION",
  },
  {
    eventId: "EVT-005",
    timestamp: "2026-12-22T19:30:00Z",
    atmId: "ATM-004",
    faultCode: "LOW_CASH",
    severity: "WARNING",
    eventStatus: "ACTIVE",
    message: "Cash level has fallen below the configured threshold.",
    dataSource: "SYNTHETIC_SIMULATION",
  },
  {
    eventId: "EVT-006",
    timestamp: "2026-12-22T18:45:00Z",
    atmId: "ATM-016",
    faultCode: "LOW_CASH",
    severity: "WARNING",
    eventStatus: "RESOLVED",
    message: "Cash level returned above the configured threshold.",
    dataSource: "SYNTHETIC_SIMULATION",
  },
  {
    eventId: "EVT-007",
    timestamp: "2026-12-22T18:20:00Z",
    atmId: "ATM-013",
    faultCode: "NETWORK_DISCONNECTED",
    severity: "CRITICAL",
    eventStatus: "RESOLVED",
    message: "ATM network connection was restored.",
    dataSource: "SYNTHETIC_SIMULATION",
  },
  {
    eventId: "EVT-008",
    timestamp: "2026-12-22T17:55:00Z",
    atmId: "ATM-018",
    faultCode: "HIGH_TEMPERATURE",
    severity: "WARNING",
    eventStatus: "RESOLVED",
    message: "ATM temperature returned to the acceptable range.",
    dataSource: "SYNTHETIC_SIMULATION",
  },
  {
    eventId: "EVT-009",
    timestamp: "2026-12-22T17:30:00Z",
    atmId: "ATM-020",
    faultCode: "LOW_CASH",
    severity: "WARNING",
    eventStatus: "RESOLVED",
    message: "Cash level was replenished.",
    dataSource: "SYNTHETIC_SIMULATION",
  },
];

