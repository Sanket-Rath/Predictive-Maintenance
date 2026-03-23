export type MachineType = "L" | "M" | "H";

export type PredictionRequest = {
  Type: MachineType;
  air_temp: number;
  process_temp: number;
  rotational_speed: number;
  torque: number;
  tool_wear: number;
};

export type FailurePredictionResponse = {
  success?: boolean;
  failure_prediction?: string;
  ai_message?: string;
  error?: string;
};

export type FailureTypePredictionResponse = {
  success?: boolean;
  failure_type_prediction?: string;
  ai_message?: string;
  error?: string;
};
