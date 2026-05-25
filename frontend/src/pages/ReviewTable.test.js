import { act, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";

import api from "../api";
import ReviewTable from "./ReviewTable";

jest.mock("../api", () => ({
  get: jest.fn(),
  patch: jest.fn()
}));

test("approving a record patches the API and removes it from the table", async () => {
  api.get.mockResolvedValueOnce({
    data: [
      {
        id: 7,
        timestamp: "2026-01-15T00:00:00Z",
        source_type_name: "SAP",
        scope_category: "Scope 1",
        normalized_amount: "26.800",
        normalized_units: "kgCO2e"
      }
    ]
  });
  api.patch.mockResolvedValueOnce({ data: { approved: true } });

  const user = userEvent.setup();
  render(<ReviewTable />);

  expect(await screen.findByText("SAP")).toBeInTheDocument();
  await act(async () => {
    await user.click(screen.getByRole("button", { name: /approve record 7/i }));
  });

  await waitFor(() => expect(api.patch).toHaveBeenCalledWith("/emissions/7/", { approved: true }));
  await waitFor(() => expect(screen.queryByText("SAP")).not.toBeInTheDocument());
});
