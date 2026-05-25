import { act, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";

import api from "../api";
import UploadPage from "./UploadPage";

jest.mock("../api", () => ({
  post: jest.fn(),
  get: jest.fn()
}));

test("uploading a SAP file posts multipart data to the SAP endpoint", async () => {
  api.post.mockResolvedValueOnce({ data: { created: 1 } });
  const user = userEvent.setup();
  render(<UploadPage kind="sap" />);

  const file = new File(["Date;PlantCode;FuelType;Volume_L\n2026-01-01;P1;diesel;10\n"], "sap.csv", {
    type: "text/csv"
  });
  await act(async () => {
    await user.upload(screen.getByLabelText(/source file/i), file);
  });
  await act(async () => {
    await user.click(screen.getByRole("button", { name: /upload file/i }));
  });

  await waitFor(() => expect(api.post).toHaveBeenCalledTimes(1));
  expect(api.post.mock.calls[0][0]).toBe("/sap_upload/");
  expect(api.post.mock.calls[0][1]).toBeInstanceOf(FormData);
  expect(api.post.mock.calls[0][2]).toEqual({ headers: { "Content-Type": "multipart/form-data" } });
  expect(await screen.findByText("Created 1 records.")).toBeInTheDocument();
});

test("travel fetch calls the travel endpoint", async () => {
  api.get.mockResolvedValueOnce({ data: { created: 3 } });
  const user = userEvent.setup();
  render(<UploadPage kind="travel" />);

  await act(async () => {
    await user.click(screen.getByRole("button", { name: /fetch travel data/i }));
  });

  await waitFor(() => expect(api.get).toHaveBeenCalledWith("/fetch_travel/"));
  expect(await screen.findByText("Created 3 records.")).toBeInTheDocument();
});
