                  }}
                />
              </div>
              {(isPhoneNumberNeeded || isSenderIdNeeded) && (
                <div className="mt-2 rounded-md bg-gray-50 p-4 pt-0">
                  {isPhoneNumberNeeded && (
                    <>
                      <Label className="pt-4">{t("custom_phone_number")}</Label>
                      <div className="block sm:flex">
                        <PhoneInput<FormValues>
                          control={form.control}
                          name={`steps.${step.stepNumber - 1}.sendTo`}
                          placeholder={t("phone_number")}
                          id={`steps.${step.stepNumber - 1}.sendTo`}
                          className="min-w-fit sm:rounded-tl-md sm:rounded-bl-md sm:border-r-transparent"
                          required
                          onChange={() => {
                            const isAlreadyVerified = !!verifiedNumbers
                              ?.concat([])
                              .find(
                                (number) => number === form.getValues(`steps.${step.stepNumber - 1}.sendTo`)
                              );
                            setNumberVerified(isAlreadyVerified);
                          }}
                        />
                        <Button
                          color="secondary"
                          disabled={numberVerified || false}
                          className={classNames(
                            "-ml-[3px] h-[40px] min-w-fit sm:block sm:rounded-tl-none sm:rounded-bl-none ",
                            numberVerified ? "hidden" : "mt-3 sm:mt-0"
                          )}
                          onClick={() =>
                            sendVerificationCodeMutation.mutate({
                              phoneNumber: form.getValues(`steps.${step.stepNumber - 1}.sendTo`) || "",
                            })
                          }>
                          {t("send_code")}
                        </Button>
                      </div>

                      {form.formState.errors.steps &&
                        form.formState?.errors?.steps[step.stepNumber - 1]?.sendTo && (
                          <p className="mt-1 text-xs text-red-500">
                            {form.formState?.errors?.steps[step.stepNumber - 1]?.sendTo?.message || ""}
                          </p>
                        )}
                      {numberVerified ? (
                        <div className="mt-1">
                          <Badge variant="green">{t("number_verified")}</Badge>
                        </div>
                      ) : (
                        <>
                          <div className="mt-3 flex">
                            <TextField
                              className=" border-r-transparent"
                              placeholder="Verification code"
                              value={verificationCode}
                              onChange={(e) => {
                                setVerificationCode(e.target.value);
                              }}
                              required
                            />
                            <Button
                              color="secondary"
                              className="-ml-[3px] rounded-tl-none rounded-bl-none "
                              disabled={verifyPhoneNumberMutation.isLoading}
                              onClick={() => {
                                verifyPhoneNumberMutation.mutate({
                                  phoneNumber: form.getValues(`steps.${step.stepNumber - 1}.sendTo`) || "",
                                  code: verificationCode,
                                });
                              }}>
                              Verify
                            </Button>
                          </div>
                        </>
                      )}
                    </>
                  )}
                </div>