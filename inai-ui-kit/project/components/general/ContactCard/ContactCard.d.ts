import * as React from 'react';

/**
 * ContactCard — from inai-design-system@1.0.0.
 */
export interface ContactCardProps {
  /** The contact to render. */
  contact: ContactCardContact;
  /** Tap handler (opens the contact). */
  onPress?: () => void;
  /** Show a selection checkbox (bulk-select mode). */
  selectable?: boolean;
  /** Selected state in bulk-select mode. */
  selected?: boolean;
  /** Selection toggle handler. */
  onSelect?: () => void;
}

export declare const ContactCard: React.ComponentType<ContactCardProps>;
