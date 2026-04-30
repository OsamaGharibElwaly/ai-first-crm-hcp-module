describe("Log Interaction Screen", () => {
  it("submits structured form payload and shows AI response", () => {
    cy.intercept("POST", "/api/interactions/log", (req) => {
      expect(req.body).to.deep.include({
        mode: "form"
      });
      expect(req.body.form).to.deep.include({
        hcpName: "Dr. Smith",
        notes: "Discussed adherence and next steps.",
        products: "Product A",
        outcome: "Follow-up in 2 weeks"
      });
      req.reply({
        statusCode: 200,
        body: { response: "AI summary generated." }
      });
    }).as("submitInteraction");

    cy.visit("/");
    cy.get('[data-testid="toggle-form-mode"]').click();
    cy.get('[data-testid="input-hcp-name"]').type("Dr. Smith");
    cy.get('[data-testid="input-date"]').type("2026-04-30");
    cy.get('[data-testid="input-notes"]').type("Discussed adherence and next steps.");
    cy.get('[data-testid="input-products"]').type("Product A");
    cy.get('[data-testid="input-outcome"]').type("Follow-up in 2 weeks");
    cy.get('[data-testid="submit-interaction"]').click();

    cy.wait("@submitInteraction");
    cy.get('[data-testid="ai-response-panel"]').contains("AI summary generated.");
  });
});
