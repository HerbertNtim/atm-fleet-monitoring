import { gql } from "@apollo/client";

export const GET_FLEET_STATUS = gql`
  query GetFleetStatus {
    fleetStatus {
      atmId
      messageId
      timestamp
      status
      temperatureC
      cashLevelPct
      connectivity
      hardwareStatus
      detectedFaults
      dataSource
    }
  }
`;

export const GET_ATM_STATUS = gql`
  query GetAtmStatus($atmId: ID!) {
    atmStatus(atmId: $atmId) {
      atmId
      messageId
      timestamp
      status
      temperatureC
      cashLevelPct
      connectivity
      hardwareStatus
      detectedFaults
      dataSource
    }
  }
`;

export const GET_ALARM_EVENTS = gql`
  query GetAlarmEvents {
    alarmEvents {
      eventId
      timestamp
      atmId
      faultCode
      severity
      eventStatus
      message
      dataSource
    }
  }
`;

export const GET_ATM_ALARM_EVENTS = gql`
  query GetAtmAlarmEvents($atmId: ID!) {
    atmAlarmEvents(atmId: $atmId) {
      eventId
      timestamp
      atmId
      faultCode
      severity
      eventStatus
      message
      dataSource
    }
  }
`;

export const GET_FLEET_SUMMARY = gql`
  query GetFleetSummary {
    fleetSummary {
      totalAtms
      onlineAtms
      offlineAtms
      degradedAtms
      faultCounts {
        faultCode
        atmCount
      }
    }
  }
`;
