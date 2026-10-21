package ru.mirea.greenhouse.model;

import java.util.Set;

/** Типы документов и допустимые роли загрузчиков. */
public enum DocumentType {
    INVOICE(true, Set.of(Role.SUPPLIER)),
    QUALITY_CERT(true, Set.of(Role.SUPPLIER)),
    PHYTOSANITARY(true, Set.of(Role.SUPPLIER)),
    ACCEPTANCE_ACT(true, Set.of(Role.BUYER)),
    CLAIM(false, Set.of(Role.BUYER)),
    AGRO_REPORT(false, Set.of(Role.AGRONOMIST));

    private final boolean required;
    private final Set<Role> allowedRoles;

    DocumentType(boolean required, Set<Role> allowedRoles) {
        this.required = required;
        this.allowedRoles = allowedRoles;
    }

    public boolean isRequired() { return required; }
    public Set<Role> getAllowedRoles() { return allowedRoles; }
}