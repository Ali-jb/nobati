import type { ReactNode } from 'react';
import { Button, Dialog, Heading, Modal, ModalOverlay } from 'react-aria-components';
import { t } from '../text';
import { Icon } from './Icon';

interface Props {
  title: string;
  isOpen: boolean;
  onClose: () => void;
  about?: string;
  children: ReactNode;
}

/** A sheet from the bottom. Only one at a time. */
export function Panel({ title, isOpen, onClose, about, children }: Props) {
  return (
    <ModalOverlay
      className="overlay"
      isOpen={isOpen}
      onOpenChange={(open) => !open && onClose()}
      isDismissable
    >
      <Modal className="sheet">
        <Dialog className="panel" data-about={about}>
          <header>
            <Heading slot="title" level={3}>
              {title}
            </Heading>
            <Button className="close" aria-label={t('common.close')} onPress={onClose}>
              <Icon name="close" />
            </Button>
          </header>
          {children}
        </Dialog>
      </Modal>
    </ModalOverlay>
  );
}
