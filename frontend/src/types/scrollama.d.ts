declare module "scrollama" {
  type StepDirection = "up" | "down";

  type StepEnterEvent = {
    element: Element;
    index: number;
    direction: StepDirection;
  };

  type Scrollama = {
    setup(options: {
      step: string;
      offset?: number;
      progress?: boolean;
    }): Scrollama;
    onStepEnter(handler: (event: StepEnterEvent) => void): Scrollama;
    destroy(): void;
  };

  export default function scrollama(): Scrollama;
}
